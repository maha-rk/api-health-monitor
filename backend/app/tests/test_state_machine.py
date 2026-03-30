"""
Tests for HealthStateMachine state transitions.

Run with:  python3 -m pytest backend/app/tests/test_state_machine.py -v
"""

# Patch the AI call before anything imports it.
# incident_manager imports generate_incident_summary at module level,
# so we must mock it before the import chain runs.
from unittest.mock import patch, MagicMock
import sys

# Stub the entire anthropic module so no API key is needed
sys.modules['anthropic'] = MagicMock()

from datetime import datetime, timezone
from backend.app.models.health_state import HealthState
from backend.app.models.check_result import CheckResult


# ── helpers ───────────────────────────────────────────────────────────────────

def make_result(success: bool, api_id: str = "test") -> CheckResult:
    return CheckResult(
        api_id=api_id,
        timestamp=datetime.now(timezone.utc),
        success=success,
    )


def make_machine():
    """Create a fresh HealthStateMachine with AI fully mocked out."""
    with patch("backend.app.incidents.incident_manager.generate_incident_summary",
               return_value="Mocked summary."):
        from backend.app.state.state_machine import HealthStateMachine
        return HealthStateMachine()


def feed(machine, outcomes: list[bool]):
    with patch("backend.app.incidents.incident_manager.generate_incident_summary",
               return_value="Mocked summary."):
        state = machine.current_state
        for outcome in outcomes:
            state = machine.record_result(make_result(outcome))
        return state


# ── tests ─────────────────────────────────────────────────────────────────────

def test_initial_state_is_healthy():
    machine = make_machine()
    assert machine.current_state == HealthState.HEALTHY


def test_healthy_stays_healthy_on_success():
    machine = make_machine()
    state = feed(machine, [True, True, True])
    assert state == HealthState.HEALTHY


def test_healthy_to_degraded_on_first_failure():
    machine = make_machine()
    state = feed(machine, [False])
    assert state == HealthState.DEGRADED


def test_degraded_to_unhealthy_on_two_consecutive_failures():
    machine = make_machine()
    feed(machine, [False, False, False])
    assert machine.current_state == HealthState.UNHEALTHY


def test_degraded_recovers_to_healthy_when_no_failures():
    machine = make_machine()
    feed(machine, [False])
    assert machine.current_state == HealthState.DEGRADED
    state = feed(machine, [True, True, True, True, True])
    assert state == HealthState.HEALTHY


def test_unhealthy_to_recovering_on_one_success():
    machine = make_machine()
    feed(machine, [False, False, False])
    assert machine.current_state == HealthState.UNHEALTHY
    state = feed(machine, [True])
    assert state == HealthState.RECOVERING


def test_recovering_to_healthy_on_three_consecutive_successes():
    machine = make_machine()
    feed(machine, [False, False, False, True])
    assert machine.current_state == HealthState.RECOVERING
    state = feed(machine, [True, True, True])
    assert state == HealthState.HEALTHY


def test_recovering_falls_back_to_degraded_on_failure():
    machine = make_machine()
    feed(machine, [False, False, False, True])
    assert machine.current_state == HealthState.RECOVERING
    state = feed(machine, [False])
    assert state == HealthState.DEGRADED


def test_severity_is_zero_when_healthy():
    machine = make_machine()
    feed(machine, [True, True, True])
    assert machine.severity == 0


def test_severity_increases_with_failures():
    machine = make_machine()
    feed(machine, [False, False, False])
    assert machine.severity > 0


def test_full_cycle_healthy_to_unhealthy_to_healthy():
    machine = make_machine()
    feed(machine, [False, False, False])
    assert machine.current_state == HealthState.UNHEALTHY
    feed(machine, [True])
    assert machine.current_state == HealthState.RECOVERING
    feed(machine, [True, True, True])
    assert machine.current_state == HealthState.HEALTHY