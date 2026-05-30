from fastapi import APIRouter, HTTPException, status

from app.schemas.chat import ChatHistoryItem, ChatRequest, ChatResponse
from app.services.chat import generate_assistant_response
from app.services.history import add_history_item, get_history_item, list_history
from app.services.knowledge import search_knowledge

router = APIRouter(prefix="/ai", tags=["ai-assistant"])


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    context, sources = search_knowledge(request.message)
    response = generate_assistant_response(request.message, context, sources)

    add_history_item(
        user_id=request.user_id,
        user_message=request.message,
        assistant_response=response,
        sources=sources,
    )

    return ChatResponse(response=response, sources=sources)


@router.get("/history", response_model=list[ChatHistoryItem])
def read_chat_history() -> list[ChatHistoryItem]:
    return list_history()


@router.get("/history/{conversation_id}", response_model=ChatHistoryItem)
def read_chat_history_item(conversation_id: int) -> ChatHistoryItem:
    history_item = get_history_item(conversation_id)
    if history_item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat history item not found.",
        )

    return history_item
