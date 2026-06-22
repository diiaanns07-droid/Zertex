from pydantic import BaseModel
from typing import List, Optional


class ChecklistItem(BaseModel):
    id: int
    step: str
    step_kz: str
    critical: bool


class EquipmentShort(BaseModel):
    id: str
    name: str
    name_kz: str
    short: str
    has_full_docs: bool


class EquipmentDetail(BaseModel):
    id: str
    name: str
    name_kz: str
    short: str
    description: Optional[str] = None
    checklist: List[ChecklistItem] = []


class ChatRequest(BaseModel):
    equipment_id: Optional[str] = None
    message: str
    language: str = "ru"


class ChatResponse(BaseModel):
    answer: str
    equipment_id: Optional[str] = None
