from backend.app.state.state_machine import HealthStateMachine
from backend.app.models.health_state import HealthState
from backend.app.models.check_result import CheckResult
from datetime import datetime


def make_result(success: bool) -> CheckResult:
    return CheckResult(
        api_id=1,
        timestamp=datetime.utcnow(),
        status_code=200 if success else 500,
        latency_ms=100,
        success=success,
    )


def test_healthy_after_successes():
    machine = HealthStateMachine()

    for _ in range(3):
        state = machine.record_result(make_result(True))

    assert state == HealthState.HEALTHY


def test_degraded_after_failures():
    machine = HealthStateMachine()

    state = machine.record_result(make_result(False))
    state = machine.record_result(make_result(False))

    assert state == HealthState.DEGRADED


def test_unhealthy_after_many_failures():
    machine = HealthStateMachine()

    for _ in range(5):
        state = machine.record_result(make_result(False))

    assert state == HealthState.UNHEALTHY


def test_recovering_after_failure_then_success():
    machine = HealthStateMachine()

    for _ in range(5):
        machine.record_result(make_result(False))

    state = machine.record_result(make_result(True))

    assert state == HealthState.RECOVERING