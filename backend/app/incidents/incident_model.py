from datetime import datetime
from pydantic import BaseModel
from typing import Optional


class Incident(BaseModel):
    timestamp: datetime
    api_id: str
    from_state: str
    to_state: str
    summary: str
    mttr_seconds: Optional[float] = None  # None if not yet resolved