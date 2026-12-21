import logging
from typing import Optional

from app.errors import Conflict, NotFound
from app.models import ALLOWED_TRANSITIONS, Item, ItemStatus
from app.repository import Repository

log = logging.getLogger(__name__)


class ItemService:
    def __init__(self, repo: Repository) -> None:
        self._repo = repo

    def create(self, name: str) -> Item:
        item = Item(name=name)
        self._repo.add(item)
        log.info("item created id=%s", item.id)
        return item

    def get(self, item_id: str) -> Item:
        item = self._repo.get(item_id)
        if item is None:
            raise NotFound(f"item {item_id} not found")
        return item

    def list(self, name: Optional[str] = None) -> list[Item]:
        return self._repo.find(lambda i: name is None or i.name == name)

    def change_status(self, item_id: str, new: ItemStatus) -> Item:
        item = self.get(item_id)  # 404 if missing
        # 1. Business rule: is this move allowed at all?
        if new not in ALLOWED_TRANSITIONS[item.status]:
            raise Conflict(f"cannot move item from {item.status.value} to {new.value}")
        # 2. Race guard: only if nobody changed it since we read it (else 409).
        updated = self._repo.update_status(item_id, expected=item.status, new=new)
        log.info("item status id=%s %s -> %s", item_id, item.status.value, new.value)
        return updated

    def delete(self, item_id: str) -> None:
        if not self._repo.delete(item_id):
            raise NotFound(f"item {item_id} not found")
        log.info("item deleted id=%s", item_id)
