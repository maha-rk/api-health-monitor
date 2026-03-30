from datetime import datetime, timezone
from typing import List, Optional
from .incident_model import Incident
from .ai_client import generate_incident_summary

API_NAMES: dict[str, str] = {
    "1": "GitHub API",
    "2": "Payments Service",
    "3": "Auth Service",
}

# Track when each API's incident started for MTTR calculation
_incident_start: dict[str, Optional[datetime]] = {}


class IncidentManager:
    def __init__(self):
        self.incidents: List[Incident] = []

    def record_incident(
        self,
        api_id: str,
        from_state: str,
        to_state: str,
        recent_results: List[bool],
        avg_latency_ms: Optional[float] = None,
    ):
        api_name = API_NAMES.get(api_id, f"API {api_id}")
        now = datetime.now(timezone.utc)

        # Calculate MTTR if this is a recovery
        mttr_seconds = None
        recovering_states = ("HEALTHY", "RECOVERING")
        degrading_states = ("DEGRADED", "UNHEALTHY")

        if from_state in degrading_states and to_state in recovering_states:
            start = _incident_start.get(api_id)
            if start:
                mttr_seconds = round((now - start).total_seconds(), 1)
                _incident_start[api_id] = None
        elif from_state == "HEALTHY" and to_state in degrading_states:
            _incident_start[api_id] = now

        summary = generate_incident_summary(
            from_state=from_state,
            to_state=to_state,
            recent_results=recent_results,
            avg_latency_ms=avg_latency_ms,
            api_name=api_name,
        )

        incident = Incident(
            timestamp=now,
            api_id=api_id,
            from_state=from_state,
            to_state=to_state,
            summary=summary,
            mttr_seconds=mttr_seconds,
        )

        self.incidents.append(incident)
        mttr_str = f" | MTTR: {mttr_seconds}s" if mttr_seconds else ""
        print(f"🚨 INCIDENT [{api_name}]: {from_state} → {to_state}{mttr_str} | {summary}")


incident_manager = IncidentManager()