from pydantic import BaseModel
from typing import Dict, List, Optional, Any
import polars as pl


class ApiProcessModel(BaseModel):
    id:                   Optional[str] = None
    gbm:                  Optional[str] = None
    job_id:               Optional[str] = None
    item_gbm:             Optional[str] = None
    post_action:          Optional[str] = None
    transformed_datasets: Dict[str, List[Dict[str, Any]]] = {}

    def get_pl_df(self, dataset_id: str) -> pl.DataFrame:
        """특정 dataset_id의 데이터를 Polars DataFrame으로 반환"""
        data = self.transformed_datasets.get(dataset_id, [])
        if not data:
            return pl.DataFrame()
        return pl.DataFrame(data)


class CommonResponse(BaseModel):
    success: bool = True
    message: str = "OK"
    data:    Optional[Any] = None
