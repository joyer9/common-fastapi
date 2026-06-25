from sqlalchemy.orm import Session
from app.core.security import verify_password, create_access_token
from typing import Optional


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def authenticate(self, username: str, password: str) -> Optional[str]:
        # TODO: DB에서 사용자 조회 후 비밀번호 검증
        # user = self.db.query(UserModel).filter(UserModel.username == username).first()
        # if not user or not verify_password(password, user.hashed_password):
        #     return None
        # return create_access_token(data={"sub": username})

        # 임시 하드코딩 (개발용)
        if username == "admin" and password == "admin":
            return create_access_token(data={"sub": username})
        return None
