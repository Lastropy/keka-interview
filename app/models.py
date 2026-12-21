from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from uuid import uuid4


class ItemStatus(str, Enum):  # str mixin: JSON shows "CREATED", and == "CREATED" works
    CREATED = "CREATED"
    IN_PROGRESS = "IN_PROGRESS"
    DONE = "DONE"


# The state machine: which status may follow which. Anything else -> 409.
ALLOWED_TRANSITIONS: dict[ItemStatus, set[ItemStatus]] = {
    ItemStatus.CREATED: {ItemStatus.IN_PROGRESS},
    ItemStatus.IN_PROGRESS: {ItemStatus.DONE},
    ItemStatus.DONE: set(),  # final state
}


@dataclass
class Item:
    name: str  # required fields first, then fields with defaults
    id: str = field(default_factory=lambda: str(uuid4()))
    status: ItemStatus = ItemStatus.CREATED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
