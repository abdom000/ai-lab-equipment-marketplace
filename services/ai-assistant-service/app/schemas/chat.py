from datetime import datetime

from pydantic import BaseModel


class ChatRequest(BaseModel):
    user_id: int | None = None
    message: str


class ChatResponse(BaseModel):
    response: str
    sources: list[str]


class ChatHistoryItem(BaseModel):
    id: int
    user_id: int | None
    user_message: str
    assistant_response: str
    sources: list[str]
    created_at: datetime
