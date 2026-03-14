from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CheckResult(BaseModel):
    api_id: int
    timestamp: datetime
    status_code: Optional[int]
    latency_ms: Optional[int]
    success: bool
    error_message: Optional[str] = None