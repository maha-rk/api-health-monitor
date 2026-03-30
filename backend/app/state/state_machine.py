from ..models.health_state import HealthState
from ..models.check_result import CheckResult
from .health_buffer import HealthBuffer
from .severity import compute_severity
from backend.app.incidents.incident_manager import incident_manager


class HealthStateMachine:
    """
    Maintains health state for a single API/service.
    Owns:
      - rolling history of check results
      - current health state
      - derived severity score
    """
    def __init__(self) -> None:
        self.current_state: HealthState = HealthState.HEALTHY
        self.buffer = HealthBuffer(size=5)
        self.severity: int = 0

    def record_result(self, result: CheckResult) -> HealthState:
        """
        Record a new health check result and update state + severity.
        This is the *only* entry point for mutating health state.
        """
        # 1. Add result to rolling buffer
        self.buffer.add(result)

        failures = self.buffer.recent_failures()
        consecutive_failures = self.buffer.consecutive_failures()
        consecutive_successes = self.buffer.consecutive_successes()

        prev_state = self.current_state

        # 2. State transition rules
        if prev_state == HealthState.HEALTHY:
            if failures >= 1:
                self.current_state = HealthState.DEGRADED

        elif prev_state == HealthState.DEGRADED:
            if consecutive_failures >= 2:
                self.current_state = HealthState.UNHEALTHY
            elif failures == 0:
                self.current_state = HealthState.HEALTHY

        elif prev_state == HealthState.UNHEALTHY:
            if consecutive_successes >= 1:
                self.current_state = HealthState.RECOVERING

        elif prev_state == HealthState.RECOVERING:
            if consecutive_successes >= 3:
                self.current_state = HealthState.HEALTHY
                self.buffer.buffer.clear()
            elif consecutive_failures >= 1:
                self.current_state = HealthState.DEGRADED

        # 3. INCIDENT DETECTION (AFTER state change)
        if prev_state != self.current_state:
            latencies = [r.latency_ms for r in self.buffer.buffer if r.latency_ms is not None]
            avg_latency = sum(latencies) / len(latencies) if latencies else None

            incident_manager.record_incident(
                api_id=result.api_id,
                from_state=prev_state.name,
                to_state=self.current_state.name,
                recent_results=[r.success for r in self.buffer.buffer],
                avg_latency_ms=avg_latency,
            )

        # 4. Derive severity from state + instability
        self.severity = compute_severity(self.current_state, self.buffer)

        return self.current_state