from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime, timezone
import httpx
import time
import random

from backend.app.state.state_machine import HealthStateMachine
from backend.app.models.check_result import CheckResult

router = APIRouter(prefix="/check", tags=["check"])

machines: dict[str, HealthStateMachine] = {}

# Track check stats and latency history per api
check_stats: dict[str, dict] = {}

# Only real URLs here — others use random simulation
REAL_URLS: dict[str, str] = {
    "1": "https://api.github.com",
}

class CheckRequest(BaseModel):
    api_id: str

@router.post("/")
async def run_check(body: CheckRequest):
    if body.api_id not in machines:
        machines[body.api_id] = HealthStateMachine()

    if body.api_id not in check_stats:
        check_stats[body.api_id] = {
            "total": 0,
            "success": 0,
            "latency_history": [],  # last 10 latencies
            "incident_start": None, # when current incident began
            "last_healthy_at": None,
        }

    machine = machines[body.api_id]
    stats = check_stats[body.api_id]
    url = REAL_URLS.get(body.api_id)

    if url:
        try:
            timeout = httpx.Timeout(connect=3.0, read=5.0, write=3.0, pool=3.0)
            start = time.monotonic()
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(url)
            latency = int((time.monotonic() - start) * 1000)
            status_code = response.status_code
            success = response.status_code < 500
        except Exception:
            success = False
            latency = None
            status_code = None
    else:
        success = random.random() > 0.4  # 40% failure rate
        latency = random.randint(80, 600) if success else None
        status_code = 200 if success else 503

    # Update stats
    stats["total"] += 1
    if success:
        stats["success"] += 1

    # Track latency history (keep last 10)
    if latency is not None:
        stats["latency_history"].append(latency)
        if len(stats["latency_history"]) > 10:
            stats["latency_history"].pop(0)

    result = CheckResult(
        api_id=body.api_id,
        timestamp=datetime.now(timezone.utc),
        success=success,
        latency_ms=latency,
        status_code=status_code,
    )

    prev_state = machine.current_state
    new_state = machine.record_result(result)

    # Track incident start/end for MTTR
    from backend.app.models.health_state import HealthState
    if prev_state == HealthState.HEALTHY and new_state != HealthState.HEALTHY:
        stats["incident_start"] = datetime.now(timezone.utc)
    if new_state == HealthState.HEALTHY and stats["incident_start"] is not None:
        stats["last_healthy_at"] = datetime.now(timezone.utc)
        stats["incident_start"] = None

    # Uptime %
    total = stats["total"]
    uptime_pct = round((stats["success"] / total) * 100, 1) if total > 0 else 100.0

    return {
        "api_id": body.api_id,
        "success": success,
        "latency_ms": latency,
        "status_code": status_code,
        "state": new_state.value,
        "severity": machine.severity,
        "uptime_pct": uptime_pct,
        "latency_history": stats["latency_history"],
    }


@router.get("/stats")
def get_stats():
    """Return uptime and latency history for all APIs."""
    result = {}
    for api_id, stats in check_stats.items():
        total = stats["total"]
        uptime_pct = round((stats["success"] / total) * 100, 1) if total > 0 else 100.0
        result[api_id] = {
            "uptime_pct": uptime_pct,
            "latency_history": stats["latency_history"],
            "total_checks": total,
        }
    return result