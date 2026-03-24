from backend.app.models.health_state import HealthState
from backend.app.models.check_result import CheckResult


def determine_next_state(
    current_state: HealthState,
    recent_results: list[CheckResult],
) -> HealthState:
    failures = [r for r in recent_results if not r.success]
    successes = [r for r in recent_results if r.success]

    # ✅ Recovery is a STATE-based transition, not count-based
    if current_state == HealthState.UNHEALTHY and recent_results[-1].success:
        return HealthState.RECOVERING

    if len(failures) >= 5:
        return HealthState.UNHEALTHY

    if len(failures) >= 2:
        return HealthState.DEGRADED

    if len(successes) >= 3:
        return HealthState.HEALTHY

    return current_state