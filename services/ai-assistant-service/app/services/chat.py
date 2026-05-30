import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from app.core.config import settings


SYSTEM_INSTRUCTION = (
    "You are the AI assistant for a university lab equipment booking marketplace. "
    "Answer using only the provided local Markdown context. Be concise, practical, "
    "and clear. If the context does not contain the answer, say that the project "
    "knowledge base does not include that information yet."
)


def generate_assistant_response(message: str, context: str, sources: list[str]) -> str:
    fallback_response = generate_markdown_fallback_response(message, context, sources)
    try:
        return _generate_ollama_response(message, context)
    except (HTTPError, URLError, TimeoutError, OSError, ValueError, KeyError, json.JSONDecodeError):
        return (
            "The local LLM was unavailable, so this response falls back to the "
            "retrieved Markdown knowledge base.\n\n"
            f"{fallback_response}"
        )


def generate_markdown_fallback_response(
    message: str,
    context: str,
    sources: list[str],
) -> str:
    if not sources:
        return (
            "Based on the project knowledge base, I could not find a matching local "
            "source for this question. The information is not available in the "
            "knowledge base yet."
        )

    return (
        "Based on the project knowledge base, here is the most relevant guidance.\n\n"
        f"{context.strip()}\n\n"
        "This response is generated from local Markdown files only. No external LLM "
        "or live service lookup was used."
    )


def _generate_ollama_response(message: str, context: str) -> str:
    request = Request(
        url=f"{settings.ollama_base_url.rstrip('/')}/api/chat",
        data=json.dumps(
            {
                "model": settings.ollama_model,
                "stream": False,
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_INSTRUCTION,
                    },
                    {
                        "role": "user",
                        "content": _build_user_prompt(message, context),
                    },
                ],
            }
        ).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=settings.ollama_timeout_seconds) as response:
        payload = json.loads(response.read().decode("utf-8"))

    content = payload["message"]["content"].strip()
    if not content:
        raise ValueError("Ollama returned an empty response.")

    return content


def _build_user_prompt(message: str, context: str) -> str:
    return (
        "Retrieved Markdown context:\n"
        "-----\n"
        f"{context.strip()}\n"
        "-----\n\n"
        "User question:\n"
        f"{message.strip()}"
    )
