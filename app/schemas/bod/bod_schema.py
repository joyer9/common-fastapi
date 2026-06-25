from pydantic import BaseModel
from typing import Optional


class BodResult(BaseModel):
    if_key:      str
    gbm_code:    str
    row_count:   int
    post_action: Optional[str] = None
    status:      str = "success"
