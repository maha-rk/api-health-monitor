from backend.app.models.health_state import HealthState
from backend.app.models.check_result import CheckResult


def determine_next_state(
    current_state: HealthState,
    recent_results: list[CheckResult],
) -> HealthState:
    failures = [r for r in recent_results if not r.success]
    successes = [r for r in recent_results if r.success]

    # Severe failure condition
    if len(failures) >= 5:
        return HealthState.UNHEALTHY

    # Degraded but not completely down
    if len(failures) >= 2:
        return HealthState.DEGRADED

    # Recovery path
    if current_state == HealthState.UNHEALTHY and len(successes) >= 1:
        return HealthState.RECOVERING

    # Stable healthy state
    if len(successes) >= 3:
        return HealthState.HEALTHY

    return current_state