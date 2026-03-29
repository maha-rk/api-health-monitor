from datetime import datetime
from .incident_model import Incident


class IncidentManager:
    def __init__(self):
        self.incidents: list[Incident] = []

    def record_incident(
        self,
        from_state: str,
        to_state: str,
        recent_results: list[bool],
        avg_latency_ms: float | None = None,
    ):
        summary = self._generate_summary(
            from_state,
            to_state,
            recent_results,
            avg_latency_ms,
        )

        incident = Incident(
            timestamp=datetime.utcnow(),
            from_state=from_state,
            to_state=to_state,
            summary=summary,
        )

        self.incidents.append(incident)

        # TEMP: log it (great for now)
        print("🚨 INCIDENT:", incident.model_dump())

    def _generate_summary(
        self,
        from_state: str,
        to_state: str,
        recent_results: list[bool],
        avg_latency_ms: float | None,
    ) -> str:
        """
        Placeholder.
        In the next step, this becomes the AI call.
        """
        failed = recent_results.count(False)

        latency_part = (
            f" Average latency was {int(avg_latency_ms)}ms."
            if avg_latency_ms
            else ""
        )

        return (
            f"System changed from {from_state} to {to_state}. "
            f"{failed} recent check(s) failed."
            f"{latency_part}"
        )
