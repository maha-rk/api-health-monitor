from typing import Dict

from backend.app.checks.http_check import run_http_check
from backend.app.models.monitored_api import MonitoredAPI
from backend.app.models.check_result import CheckResult
from backend.app.state.state_machine import HealthStateMachine
from backend.app.models.health_state import HealthState


class MonitorService:
    """
    Coordinates HTTP health checks and health state transitions
    for monitored APIs.
    """

    def __init__(self):
        self._machines: Dict[int, HealthStateMachine] = {}

    async def run_check(self, api: MonitoredAPI) -> tuple[HealthState, CheckResult]:
        if api.id not in self._machines:
            self._machines[api.id] = HealthStateMachine()

        machine = self._machines[api.id]
        result = await run_http_check(api)
        new_state = machine.record_result(result)

        return new_state, result

    def get_current_state(self, api_id: int) -> HealthState | None:
        machine = self._machines.get(api_id)
        return machine.current_state if machine else None