from fastapi import APIRouter, Depends
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse

from app.schemas.common import ApiProcessModel
from app.config.container import get_api_process_model, get_current_user
from app.services.impl.asn_service import AsnService

router = APIRouter()


@router.post("/{gbm_code}")
async def processing(
    gbm_code: str,
    request: ApiProcessModel = Depends(get_api_process_model),
    current_user=Depends(get_current_user)
):
    svc = AsnService()

    if request.id == "gscm.asn.asn_header":
        df = request.get_pl_df("asn_header")
    elif request.id == "gscm.asn.asn_detail":
        df = request.get_pl_df("asn_detail")
    else:
        raise ValueError(f"No valid interface key - {request.id}")

    result = await svc.process(
        if_key=request.id,
        data_df=df,
        gbm_code=gbm_code,
        item_gbm=request.item_gbm,
        post_action=request.post_action
    )

    return JSONResponse(status_code=200, content=jsonable_encoder(result))
