from typing import Optional

from fastapi import APIRouter, Depends, Response

from app.deps import get_alert_service
from app.schemas import CreateAlertRequest, AlertResponse
from app.service import AlertService

router = APIRouter(prefix="")


@router.post("/alert", status_code=201, response_model=AlertResponse)
def create_alert(req: CreateAlertRequest, service: AlertService = Depends(get_alert_service)):
    return AlertResponse.from_domain(service.create_alert(req))


@router.get("/incidents", response_model=AlertResponse)
def get_alert(alert_id: str, service: AlertService = Depends(get_alert_service)):
    return AlertResponse.from_domain(service.get(alert_id))