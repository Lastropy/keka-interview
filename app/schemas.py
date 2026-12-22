from datetime import datetime

from pydantic import BaseModel, Field

from app.models import Alert, AlertSeverity


class CreateAlertRequest(BaseModel):
    serviceId: str = Field(min_length=1, max_length=100)
    severity: AlertSeverity
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(min_length=1, max_length=100)
    dedup_key: str = Field(min_length=1)
    timestamp: datetime
    # A client-sent enum goes here the same way, e.g. `severity: Severity`;
    # pydantic rejects unknown values with 422.



class AlertResponse(BaseModel):
    id: str
    title: str
    created_at: datetime

    @classmethod
    def from_domain(cls, alert: Alert) -> "AlertResponse":
        return cls(id=alert.id, title=alert.title, created_at=alert.created_at)
    
class GetIncidentResponse(BaseModel):
    incident_id: str
    service_id : str
# "severity": "CRITICAL",
# "title": "Payment gateway timeout",
# "description": "p99 latency > 5s for 3 minutes",
# "status": "NOTIFIED", // TRIGGERED | NOTIFIED | RESOLVED
# "createdAt": "2026-06-09T10:15:31Z",
# "notification": {
# "channel": "PHONE",
# "status": "SENT", // SENT | FAILED | SKIPPED
# "providerCallId": "CA-7781", // from the provider on success, else null
# "lastError": null // short reason when FAILED
