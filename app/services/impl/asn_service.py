import polars as pl
from typing import Optional


class AsnService:

    async def process(
        self,
        if_key: str,
        data_df: pl.DataFrame,
        gbm_code: str,
        item_gbm: Optional[str] = None,
        post_action: Optional[str] = None
    ) -> dict:
        # TODO: 실제 비즈니스 로직 구현
        # Oracle에서 기준 데이터 조회 후 Kudu에 저장하는 패턴 예시
        return {
            "if_key":      if_key,
            "gbm_code":    gbm_code,
            "row_count":   len(data_df),
            "post_action": post_action,
            "status":      "success"
        }
