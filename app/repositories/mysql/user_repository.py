from sqlalchemy.orm import Session
from typing import Optional


class UserRepository:
    """MySQL 사용자 조회 리포지토리"""

    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str) -> Optional[dict]:
        # TODO: UserModel 정의 후 실제 조회 구현
        # return self.db.query(UserModel).filter(UserModel.username == username).first()
        return None
