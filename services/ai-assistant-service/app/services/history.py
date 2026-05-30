from datetime import datetime, timezone

from app.schemas.chat import ChatHistoryItem

_history: list[ChatHistoryItem] = []
_next_history_id = 1


def add_history_item(
    user_id: int | None,
    user_message: str,
    assistant_response: str,
    sources: list[str],
) -> ChatHistoryItem:
    global _next_history_id

    history_item = ChatHistoryItem(
        id=_next_history_id,
        user_id=user_id,
        user_message=user_message,
        assistant_response=assistant_response,
        sources=sources,
        created_at=datetime.now(timezone.utc),
    )
    _history.append(history_item)
    _next_history_id += 1

    return history_item


def list_history() -> list[ChatHistoryItem]:
    return _history


def get_history_item(conversation_id: int) -> ChatHistoryItem | None:
    for history_item in _history:
        if history_item.id == conversation_id:
            return history_item

    return None
