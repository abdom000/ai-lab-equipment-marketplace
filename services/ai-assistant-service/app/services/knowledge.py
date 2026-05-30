import re
from pathlib import Path

KNOWLEDGE_BASE_DIR = Path("/knowledge_base")
FAQ_FILENAME = "faq.md"


def load_knowledge_files() -> dict[str, str]:
    if not KNOWLEDGE_BASE_DIR.exists():
        return {}

    knowledge_files: dict[str, str] = {}
    for file_path in sorted(KNOWLEDGE_BASE_DIR.glob("*.md")):
        knowledge_files[file_path.name] = file_path.read_text(encoding="utf-8")

    return knowledge_files


def search_knowledge(message: str) -> tuple[str, list[str]]:
    knowledge_files = load_knowledge_files()
    if not knowledge_files:
        return "No local knowledge files are available yet.", []

    keywords = _extract_keywords(message)
    scored_matches: list[tuple[int, str, str]] = []

    for filename, content in knowledge_files.items():
        normalized_content = content.lower()
        score = sum(1 for keyword in keywords if keyword in normalized_content)
        if score > 0:
            scored_matches.append((score, filename, content))

    if not scored_matches:
        fallback_context = knowledge_files.get(
            FAQ_FILENAME,
            "The requested information is not available in the knowledge base yet.",
        )
        return fallback_context, [FAQ_FILENAME] if FAQ_FILENAME in knowledge_files else []

    scored_matches.sort(key=lambda item: item[0], reverse=True)
    top_matches = scored_matches[:3]
    context = "\n\n".join(content for _, _, content in top_matches)
    sources = [filename for _, filename, _ in top_matches]

    return context, sources


def _extract_keywords(message: str) -> list[str]:
    words = re.findall(r"[a-zA-Z0-9_]+", message.lower())
    stop_words = {
        "a",
        "an",
        "and",
        "are",
        "about",
        "can",
        "do",
        "for",
        "how",
        "i",
        "is",
        "me",
        "of",
        "on",
        "or",
        "tell",
        "the",
        "to",
        "what",
        "when",
        "with",
    }

    return [word for word in words if len(word) > 2 and word not in stop_words]
