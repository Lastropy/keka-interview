"""Composition root: build each object once and hand it to the routes."""
from app.clients import ProviderClient
from app.config import settings
from app.repository import InMemoryRepository
from app.service import ItemService

item_repo = InMemoryRepository()  # one line per entity
provider_client = ProviderClient(settings)
item_service = ItemService(item_repo)


def get_item_service() -> ItemService:
    return item_service
