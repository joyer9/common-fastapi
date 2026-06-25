from fastapi import APIRouter
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.asn.asn_router import router as asn_router
from app.api.v1.endpoints.bod.bod_router import router as bod_router
from app.api.v1.endpoints.plc.plc_router import router as plc_router

api_router = APIRouter(prefix="/api/gscm/v1")

api_router.include_router(auth_router,  prefix="/auth",  tags=["auth"])
api_router.include_router(asn_router,   prefix="/asn",   tags=["asn"])
api_router.include_router(bod_router,   prefix="/bod",   tags=["bod"])
api_router.include_router(plc_router,   prefix="/plc",   tags=["plc"])
