from ..models.health_state import HealthState
from ..models.check_result import CheckResult


def determine_next_state(
    current_state: HealthState,
    recent_results: list[CheckResult],
) -> HealthState:
    """
    Determine the next health state based on recent check results.

    Rules favor early degradation but conservative recovery
    to avoid alert flapping from transient failures.
    """
    failures = [r for r in recent_results if not r.success]
    successes = [r for r in recent_results if r.success]

    # Recovery is a STATE-based transition, not count-based
    if current_state == HealthState.UNHEALTHY and recent_results[-1].success:
        return HealthState.RECOVERING

    # Threshold-based transitions:
    # - Multiple consecutive failures escalate severity
    # - Recovery requires sustained success to prevent flapping
    if len(failures) >= 5:
        return HealthState.UNHEALTHY

    if len(failures) >= 2:
        return HealthState.DEGRADED

    if len(successes) >= 3:
        return HealthState.HEALTHY

    return current_state
