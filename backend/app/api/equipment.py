from fastapi import APIRouter, HTTPException
from app.services.knowledge_service import get_equipment_list, get_equipment_detail

router = APIRouter()


@router.get("/")
def list_equipment():
    return get_equipment_list()


@router.get("/{equipment_id}")
def detail_equipment(equipment_id: str):
    data = get_equipment_detail(equipment_id)
    if not data:
        raise HTTPException(status_code=404, detail="Equipment not found")
    return data
