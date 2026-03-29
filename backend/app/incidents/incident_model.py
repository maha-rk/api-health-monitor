from datetime import datetime
from pydantic import BaseModel
from typing import Literal

class Incident(BaseModel):
    timestamp: datetime
    from_state: str
    to_state: str
    summary: str