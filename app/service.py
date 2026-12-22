import logging
from typing import Optional

from app.errors import Conflict, NotFound
from app.models import ALLOWED_TRANSITIONS, Alert, AlertSeverity
from app.schemas import CreateAlertRequest
from app.repository import Repository

log = logging.getLogger(__name__)


class AlertService:
    def __init__(self, alert_repo: Repository, incident_repo: Repository) -> None:
        self._alert_repo = alert_repo
        self._incident_repo = incident_repo
        self.lock = lock()

    def create_alert(self, alert_details: CreateAlertRequest) -> Alert:
        if self._incident_repo.get(alert_details.dedup_key) is None:
            with self.lock:
                self._incident_repo.create(alert_details.dedup_key, alert_details.title) # ...
        log.info("incident created id=%s", alert.id)
        alert = Alert(title=alert_details.title, description=alert_details.description, incident_id=alert_details.dedup_key)
        self._alert_repo.add(alert)
        log.info("alert created id=%s", alert.id)
        return alert

    def get(self, alert_id: str) -> Alert:
        alert = self._repo.get(alert_id)
        if alert is None:
            raise NotFound(f"alert {alert_id} not found")
        return alert

    def list(self, name: Optional[str] = None) -> list[Alert]:
        return self._repo.find(lambda i: name is None or i.name == name)

    def change_status(self, alert_id: str, new: AlertStatus) -> Alert:
        alert = self.get(alert_id)  # 404 if missing
        # 1. Business rule: is this move allowed at all?
        if new not in ALLOWED_TRANSITIONS[alert.status]:
            raise Conflict(f"cannot move alert from {alert.status.value} to {new.value}")
        # 2. Race guard: only if nobody changed it since we read it (else 409).
        updated = self._repo.update_status(alert_id, expected=alert.status, new=new)
        log.info("alert status id=%s %s -> %s", alert_id, alert.status.value, new.value)
        return updated

    def delete(self, alert_id: str) -> None:
        if not self._repo.delete(alert_id):
            raise NotFound(f"alert {alert_id} not found")
        log.info("alert deleted id=%s", alert_id)
