from backend.app.models.health_state import HealthState
from backend.app.models.check_result import CheckResult
from backend.app.rules.transition_rules import determine_next_state


class HealthStateMachine:
    def __init__(self):
        self.current_state = HealthState.HEALTHY
        self.history: list[CheckResult] = []

    def record_result(self, result: CheckResult) -> HealthState:
        self.history.append(result)

        # Only keep last 5 checks
        recent_results = self.history[-5:]

        self.current_state = determine_next_state(
            self.current_state,
            recent_results,
        )

        return self.current_state