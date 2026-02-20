from fastapi import APIRouter
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.services.chat_service import ChatService

router = APIRouter(tags=["Chat"])

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    response = await ChatService.generate_response(
        session_id=request.session_id,
        message=request.message
    )
    return ChatResponse(reply=response)