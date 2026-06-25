class AsnKuduRepository:
    """Kudu/Impala(NSCM, R/W) ASN 데이터 저장/조회"""

    def __init__(self, conn):
        self.conn = conn

    def save(self, rows: list):
        # TODO: NSCM Kudu 적재 쿼리 구현
        return len(rows)
