from pydantic import BaseModel, HttpUrl
from typing import Optional

class MonitoredAPI(BaseModel):
    id: int
    name: str
    url: HttpUrl
    method: str = "GET"
    expected_status: int = 200
    latency_threshold_ms: Optional[int] = None