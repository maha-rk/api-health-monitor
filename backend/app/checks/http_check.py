import time
from datetime import datetime

import httpx

from backend.app.models.monitored_api import MonitoredAPI
from backend.app.models.check_result import CheckResult


async def run_http_check(api: MonitoredAPI) -> CheckResult:
    """
    Executes an HTTP request against a monitored API and returns a CheckResult.
    """
    start_time = time.monotonic()

    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.request(
                method=api.method,
                url=str(api.url),
            )

        latency_ms = int((time.monotonic() - start_time) * 1000)
        success = response.status_code == api.expected_status

        return CheckResult(
            api_id=api.id,
            timestamp=datetime.utcnow(),
            status_code=response.status_code,
            latency_ms=latency_ms,
            success=success,
        )

    except Exception as exc:
        latency_ms = int((time.monotonic() - start_time) * 1000)

        return CheckResult(
            api_id=api.id,
            timestamp=datetime.utcnow(),
            status_code=None,
            latency_ms=latency_ms,
            success=False,
            error_message=str(exc),
        )