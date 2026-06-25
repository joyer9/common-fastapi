from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from app.core.security import decode_token
from app.schemas.common import ApiProcessModel
from app.schemas.auth import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/gscm/v1/auth/login")


# JWT 토큰 검증 → 현재 사용자 반환
async def get_current_user(token: str = Depends(oauth2_scheme)) -> TokenData:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    username = payload.get("sub")
    if username is None:
        raise credentials_exception
    return TokenData(username=username)


# 미들웨어에서 저장한 ApiProcessModel 꺼내기
def get_api_process_model(request: Request) -> ApiProcessModel:
    model = getattr(request.state, "api_process_model", None)
    if model is None:
        raise HTTPException(status_code=400, detail="Request body parsing failed")
    return model
