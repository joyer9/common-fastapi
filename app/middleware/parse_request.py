import json
from fastapi import Request
from fastapi.responses import JSONResponse
from typing import Dict, List
from app.schemas.common import ApiProcessModel


async def parse_request_dataset(request: Request, call_next):
    # POST, PUT, PATCH 요청만 파싱
    if request.method not in ["POST", "PUT", "PATCH"]:
        response = await call_next(request)
        return response

    # auth 경로는 파싱 제외 (로그인은 datasets 구조 아님)
    if "/auth/" in request.url.path:
        response = await call_next(request)
        return response

    body = await request.body()
    body_str = body.decode("utf-8", errors="replace").strip()

    try:
        request_body = json.loads(body_str)
        datasets = request_body.get("datasets", [])

        # Column-Oriented → Row-Oriented 변환
        transformed_datasets: Dict[str, List[Dict]] = {}

        for dataset in datasets:
            set_id   = dataset.get("dataset_id")
            columns  = dataset.get("columns", [])
            row_list = dataset.get("values", [])

            transformed_datasets[set_id] = []

            for row in row_list:
                t_dataset = {}
                for col, val in zip(columns, row):
                    t_dataset[col] = val if val or val == 0 else None
                transformed_datasets[set_id].append(t_dataset)

        # ApiProcessModel 생성 후 request.state에 저장
        dt = {
            "id":                   request_body.get("id"),
            "gbm":                  request_body.get("gbm"),
            "job_id":               request_body.get("job_id"),
            "item_gbm":             request_body.get("item_gbm"),
            "post_action":          request_body.get("post_action"),
            "transformed_datasets": transformed_datasets
        }
        api_process_model = ApiProcessModel(**dt)
        request.state.api_process_model = api_process_model

    except json.JSONDecodeError:
        return JSONResponse(status_code=400, content={"detail": "Invalid JSON format"})
    except Exception as e:
        return JSONResponse(status_code=400, content={"detail": str(e)})

    response = await call_next(request)
    return response
