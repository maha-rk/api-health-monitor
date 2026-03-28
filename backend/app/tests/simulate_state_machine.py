from datetime import datetime, timezone

from ..models.check_result import CheckResult
from ..state.state_machine import HealthStateMachine


def fake_check(
    api_id: str,
    success: bool,
    latency: int | None = None,
) -> CheckResult:
    return CheckResult(
        api_id=api_id,
        success=success,
        latency_ms=latency,
        timestamp=datetime.now(timezone.utc),
    )


if __name__ == "__main__":
    machine = HealthStateMachine()

    sequence = [
        fake_check("1", True),
        fake_check("1", False),
        fake_check("1", False),
        fake_check("1", False),
        fake_check("1", True),
        fake_check("1", True),
        fake_check("1", True),
    ]

    for result in sequence:
        state = machine.record_result(result)
        print(
            f"Result: {result.success} | "
            f"State: {state} | "
            f"Severity: {machine.severity}"
        )