from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class ItemStatus(str, Enum):  # str mixin: JSON shows "CREATED", and == "CREATED" works
    CREATED = "CREATED"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"
    
class AlertSeverity(str, Enum):  # str mixin: JSON shows "CREATED", and == "CREATED" works
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"

class IncidentStatus(str, Enum):  # str mixin: JSON shows "CREATED", and == "CREATED" works
    TRIGGERED = "TRIGGERED"
    NOTIFIED = "NOTIFIED"
    RESOLVED = "RESOLVED"

class NotificationChannel(str, Enum):  # str mixin: JSON shows "CREATED", and == "CREATED" works
    PHONE = "PHONE"
    
class NotificationStatus(str, Enum):  # str mixin: JSON shows "CREATED", and == "CREATED" works
    CREATED = "CREATED"
    DELIVERED = "DELIVERED"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    
# The state machine: which status may follow which. Anything else -> 409.
ALLOWED_TRANSITIONS: dict[ItemStatus, set[ItemStatus]] = {
    ItemStatus.CREATED: {ItemStatus.IN_PROGRESS},
    ItemStatus.IN_PROGRESS: {ItemStatus.DONE},
    ItemStatus.DONE: set(),  # final state
}


@dataclass
class Alert:
    title: str  # required fields first, then fields with defaults
    description: str  # required fields first, then fields with defaults
    incident_id: str
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

@dataclass
class Incident:
    title: str  # required fields first, then fields with defaults
    description: str  # required fields first, then fields with defaults
    service_id: str
    severity:  AlertSeverity 
    status: IncidentStatus
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    
@dataclass
class Notification:
    incident_id: str 
    channel: NotificationChannel
    status: NotificationStatus
    address: str # phone no 
    lastError: str | None 