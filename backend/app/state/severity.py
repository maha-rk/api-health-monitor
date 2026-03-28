from ..models.health_state import HealthState
from .health_buffer import HealthBuffer

BASE_SEVERITY = {
    HealthState.HEALTHY: 0,
    HealthState.RECOVERING: 2,
    HealthState.DEGRADED: 4,
    HealthState.UNHEALTHY: 8,
}

def compute_severity(state: HealthState, buffer: HealthBuffer) -> int:
    severity = BASE_SEVERITY[state]
    severity += buffer.recent_failures()
    return min(severity, 10)