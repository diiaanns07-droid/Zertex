from fastapi import APIRouter
from app.models.equipment import ChatRequest, ChatResponse
from app.services.ai_service import ask_ai

router = APIRouter()


@router.post("/", response_model=ChatResponse)
def chat(request: ChatRequest):
    answer = ask_ai(
        message=request.message,
        equipment_id=request.equipment_id,
    )
    return ChatResponse(answer=answer, equipment_id=request.equipment_id)
