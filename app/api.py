from typing import Optional

from fastapi import APIRouter, Depends, Response

from app.deps import get_item_service
from app.schemas import ChangeStatusRequest, CreateItemRequest, ItemResponse
from app.service import ItemService

router = APIRouter(prefix="/items", tags=["items"])


@router.post("", status_code=201, response_model=ItemResponse)
def create_item(req: CreateItemRequest, service: ItemService = Depends(get_item_service)):
    return ItemResponse.from_domain(service.create(req.name))


@router.get("/{item_id}", response_model=ItemResponse)
def get_item(item_id: str, service: ItemService = Depends(get_item_service)):
    return ItemResponse.from_domain(service.get(item_id))


@router.get("", response_model=list[ItemResponse])
def list_items(name: Optional[str] = None, service: ItemService = Depends(get_item_service)):
    # Filters are query parameters: GET /items?name=x
    return [ItemResponse.from_domain(i) for i in service.list(name)]


@router.patch("/{item_id}/status", response_model=ItemResponse)
def change_status(
    item_id: str, req: ChangeStatusRequest, service: ItemService = Depends(get_item_service)
):
    return ItemResponse.from_domain(service.change_status(item_id, req.status))


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: str, service: ItemService = Depends(get_item_service)):
    service.delete(item_id)
    return Response(status_code=204)  # 204 = success, no body
