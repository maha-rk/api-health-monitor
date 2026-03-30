import pytest
from backend.app.services.monitor_service import MonitorService
from backend.app.models.monitored_api import MonitoredAPI
from backend.app.models.health_state import HealthState


@pytest.mark.asyncio
async def test_monitor_service_creates_state_machine():
    service = MonitorService()

    api = MonitoredAPI(
        id=1,
        name="Test API",
        url="https://example.com",
    )

    state, result = await service.run_check(api)

    assert state in {
        HealthState.HEALTHY,
        HealthState.DEGRADED,
        HealthState.UNHEALTHY,
        HealthState.RECOVERING,
    }
    assert result.api_id == api.id