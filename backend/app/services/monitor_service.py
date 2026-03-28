from typing import Dict, Tuple, Optional

from backend.app.checks.http_check import run_http_check
from backend.app.models.check_result import CheckResult
from backend.app.models.health_state import HealthState
from backend.app.state.state_machine import HealthStateMachine


class MonitorService:
    """
    Coordinates HTTP health checks and delegates all health-state
    decisions to per-service HealthStateMachine instances.
    """

    def __init__(self) -> None:
        # One state machine per monitored API/service
        self._machines: Dict[str, HealthStateMachine] = {}

    def _get_machine(self, api_id: str) -> HealthStateMachine:
        """
        Get or create the HealthStateMachine for a given API.
        """
        if api_id not in self._machines:
            self._machines[api_id] = HealthStateMachine()
        return self._machines[api_id]

    async def run_check(self, api_id: str) -> Tuple[HealthState, int, CheckResult]:
        """
        Run a health check for the given API and update its health state.

        Returns:
            (current_state, severity, check_result)
        """
        machine = self._get_machine(api_id)

        # Run the actual HTTP check
        result: CheckResult = await run_http_check(api_id)

        # Delegate all state logic to the state machine
        current_state: HealthState = machine.record_result(result)
        severity: int = machine.severity

        return current_state, severity, result

    def get_current_state(self, api_id: str) -> Optional[HealthState]:
        """
        Return the current health state for an API, if it exists.
        """
        machine = self._machines.get(api_id)
        return machine.current_state if machine else None

    def get_current_severity(self, api_id: str) -> Optional[int]:
        """
        Return the current severity score for an API, if it exists.
        """
        machine = self._machines.get(api_id)
        return machine.severity if machine else None