from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.v1.api import api_router
from app.middleware.cors import add_cors_middleware
from app.middleware.process_time import add_process_time_header
from app.middleware.parse_request import parse_request_dataset
from app.core.exceptions.handlers import register_exception_handlers
from app.config.settings import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    docs_url=settings.app_docs_url,
    redoc_url=settings.app_redoc_url,
)

# 1. CORS 미들웨어 (config.*.yaml 의 cors 값 사용)
add_cors_middleware(app)

# 2. 처리시간 측정 미들웨어
app.middleware("http")(add_process_time_header)

# 3. 요청 데이터 파싱 미들웨어 (Column→Row 변환)
app.middleware("http")(parse_request_dataset)

# 정적 파일
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# 라우터 등록
app.include_router(api_router)

# 예외 핸들러 등록
register_exception_handlers(app)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=settings.app_debug,
    )
