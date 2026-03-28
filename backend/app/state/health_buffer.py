from collections import deque
from dataclasses import dataclass
from datetime import datetime

@dataclass
class HealthCheckResult:
    success: bool
    latency_ms: int | None
    timestamp: datetime

class HealthBuffer:
    def __init__(self, size: int = 5):
        self.buffer = deque(maxlen=size)

    def add(self, result: HealthCheckResult):
        self.buffer.append(result)

    def recent_failures(self) -> int:
        return sum(1 for r in self.buffer if not r.success)

    def consecutive_failures(self) -> int:
        count = 0
        for r in reversed(self.buffer):
            if r.success:
                break
            count += 1
        return count

    def consecutive_successes(self) -> int:
        count = 0
        for r in reversed(self.buffer):
            if not r.success:
                break
            count += 1
        return count