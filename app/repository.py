"""Storage for any dataclass that has an `id` (and a `status`, for update_status).

One instance per entity, in deps.py:
    alert_repo = InMemoryRepository()

Acts like a DB table:
- returns copies, so a change is saved only when you call update()
- a lock makes each check-and-write atomic, like one SQL statement
"""
import threading
from abc import ABC, abstractmethod
from dataclasses import replace
from typing import Any, Callable, Optional

from app.errors import Conflict, NotFound


class Repository(ABC):
    @abstractmethod
    def add(self, entity: Any) -> None: ...

    @abstractmethod
    def get(self, entity_id: str) -> Any: ...

    @abstractmethod
    def find(self, where: Optional[Callable[[Any], bool]] = None) -> list[Any]: ...

    @abstractmethod
    def update(self, entity: Any) -> None: ...

    @abstractmethod
    def update_status(self, entity_id: str, expected: Any, new: Any) -> Any: ...

    @abstractmethod
    def delete(self, entity_id: str) -> bool: ...


class InMemoryRepository(Repository):
    def __init__(self) -> None:
        self._rows: dict[str, Any] = {}  # id -> entity
        self._lock = threading.Lock()

    def add(self, entity: Any) -> None:
        with self._lock:
            if entity.id in self._rows:
                raise Conflict(f"{entity.id} already exists")
            self._rows[entity.id] = replace(entity)

    def get(self, entity_id: str) -> Any:
        """Returns a copy, or None if missing."""
        with self._lock:
            row = self._rows.get(entity_id)
            return replace(row) if row is not None else None

    def find(self, where: Optional[Callable[[Any], bool]] = None) -> list[Any]:
        """SQL: SELECT * WHERE ...   Example: find(lambda n: n.alert_id == alert_id)"""
        with self._lock:
            return [replace(r) for r in self._rows.values() if where is None or where(r)]

    def update(self, entity: Any) -> None:
        with self._lock:
            if entity.id not in self._rows:
                raise NotFound(f"{entity.id} not found")
            self._rows[entity.id] = replace(entity)

    def update_status(self, entity_id: str, expected: Any, new: Any) -> Any:
        """Compare-and-set: change status only if it is still `expected`.

        SQL: UPDATE t SET status = :new WHERE id = :id AND status = :expected
        rowcount 1 -> won; rowcount 0 -> SELECT to tell missing (404) from changed (409).
        """
        with self._lock:
            row = self._rows.get(entity_id)
            if row is None:
                raise NotFound(f"{entity_id} not found")
            if row.status != expected:
                raise Conflict(f"{entity_id} is {row.status.value}, expected {expected.value}")
            row.status = new
            return replace(row)

    def delete(self, entity_id: str) -> bool:
        """True if it existed. SQL: DELETE ... WHERE id = :id, then rowcount == 1."""
        with self._lock:
            return self._rows.pop(entity_id, None) is not None
