from datetime import datetime

from pydantic import BaseModel, Field

from app.models import Item, ItemStatus


class CreateItemRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    # A client-sent enum goes here the same way, e.g. `severity: Severity`;
    # pydantic rejects unknown values with 422.


class ChangeStatusRequest(BaseModel):
    status: ItemStatus  # unknown value -> 422 before the route runs


class ItemResponse(BaseModel):
    id: str
    name: str
    status: ItemStatus
    created_at: datetime

    @classmethod
    def from_domain(cls, item: Item) -> "ItemResponse":
        return cls(id=item.id, name=item.name, status=item.status, created_at=item.created_at)
