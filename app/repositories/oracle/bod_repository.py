class BodOracleRepository:
    """Oracle(GSCM, Read Only) BOD 기준 데이터 조회"""

    def __init__(self, conn):
        self.conn = conn

    def fetch_reference(self, gbm_code: str):
        # TODO: GSCM 기준 데이터 조회 쿼리 구현
        return []
