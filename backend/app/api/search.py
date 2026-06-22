from fastapi import APIRouter
from app.services.knowledge_service import get_equipment_list

router = APIRouter()


@router.get("/")
def search(q: str = ""):
    all_equipment = get_equipment_list()
    if not q:
        return all_equipment
    q_lower = q.lower()
    return [
        e for e in all_equipment
        if q_lower in e["name"].lower()
        or q_lower in e["name_kz"].lower()
        or q_lower in e["short"].lower()
    ]
