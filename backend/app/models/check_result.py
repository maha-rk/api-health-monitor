from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CheckResult(BaseModel):
    api_id: str
    timestamp: datetime
    status_code: Optional[int] = None
    latency_ms: Optional[int] = None
    success: bool
    error_message: Optional[str] = None
