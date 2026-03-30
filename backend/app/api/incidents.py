from fastapi import APIRouter
from backend.app.incidents.incident_manager import incident_manager

router = APIRouter(prefix="/incidents", tags=["incidents"])


@router.get("/")
def list_incidents():
    """
    Return all recorded incidents (newest last).
    """
    return [
        incident.model_dump()
        for incident in incident_manager.incidents
    ]