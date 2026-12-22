"""Composition root: build each object once and hand it to the routes."""
from app.clients import ProviderClient
from app.config import settings
from app.repository import InMemoryRepository
from app.service import AlertService
from app.models import AlertSeverity, NotificationChannel, NotificationStatus

alert_repo = InMemoryRepository()  # one line per entity
incident_repo = InMemoryRepository()  # one line per entity
alert_service = AlertService(alert_repo, incident_repo)
provider_client = ProviderClient(settings)

def get_alert_service() -> AlertService:
    return alert_service

def get_notification_rules():
    '''
    CRITICAL → place a phone call via the Exotel mock to the on-call number for that 
    service, with the alert message as the spoken text.
    • WARNING → no phone call. Record the incident with notification status SKIPPED 
    (reason: severity below threshold).
    • INFO → record the incident only. No notification.
'''
    return {
        AlertSeverity.CRITICAL: {
            "notificationChannels": [NotificationChannel.PHONE],
            "recordIncident": True,
            "notificationStatus": NotificationStatus.CREATED
        },
        AlertSeverity.WARNING:{
            "notificationChannels": [],
            "recordIncident": True,
            "notificationStatus": NotificationStatus.SKIPPED
        },
        AlertSeverity.INFO: {
            "notificationChannels": [],
            "recordIncident": False,
            "notificationStatus": None
        }
    }
    
def get_service_ids():
    return ["svc-payments", "svc-checkout", "svc-search"]

def get_on_call_channels():
    return {
        "svc-payments": "+919900112233",
        "svc-checkout": "+919900445566",
        "svc-search": "+919900778899"
    }

    