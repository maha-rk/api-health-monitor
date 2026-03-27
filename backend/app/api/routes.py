from typing import Dict

from fastapi import APIRouter, HTTPException

from backend.app.models.monitored_api import MonitoredAPI
from backend.app.services.monitor_service import MonitorService
from backend.app.models.health_state import HealthState


router = APIRouter()
monitor_service = MonitorService()

# In-memory store for registered APIs (DB comes later)
_registered_apis: Dict[int, MonitoredAPI] = {}


@router.post("/apis", response_model=MonitoredAPI)
def register_api(api: MonitoredAPI):
    """
    Register a new API to be monitored.
    """
    if api.id in _registered_apis:
        raise HTTPException(status_code=400, detail="API with this ID already exists")

    _registered_apis[api.id] = api
    return api


@router.post("/apis/{api_id}/check")
async def run_health_check(api_id: int):
    """
    Run a health check for a registered API.
    """
    api = _registered_apis.get(api_id)
    if not api:
        raise HTTPException(status_code=404, detail="API not found")

    state, result = await monitor_service.run_check(api)
    return {
        "api_id": api_id,
        "state": state,
        "check_result": result,
    }


@router.get("/apis/{api_id}/state", response_model=HealthState)
def get_current_state(api_id: int):
    """
    Get the current health state of a registered API.
    """
    state = monitor_service.get_current_state(api_id)
    if state is None:
        raise HTTPException(status_code=404, detail="API has no recorded state")

    return state