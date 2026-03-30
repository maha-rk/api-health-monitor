from datetime import datetime

from ..models.check_result import CheckResult
from ..state.state_machine import HealthStateMachine


def fake_check(success: bool, latency: int | None = None) -> CheckResult:
    return CheckResult(
        success=success,
        latency_ms=latency,
        timestamp=datetime.utcnow()
    )


if __name__ == "__main__":
    machine = HealthStateMachine()

    sequence = [
        fake_check(True),
        fake_check(False),
        fake_check(False),
        fake_check(False),
        fake_check(True),
        fake_check(True),
        fake_check(True),
    ]

    for result in sequence:
        state = machine.record_result(result)
        print(
            f"Result: {result.success} | "
            f"State: {state} | "
            f"Severity: {machine.severity}"
        )