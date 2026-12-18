"""Remembers every pin made so the bot never repeats itself."""
import json
from datetime import datetime, timezone

from .config import DATA

HISTORY_FILE = DATA / "history.json"


def load() -> list[dict]:
    if HISTORY_FILE.exists():
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    return []


def save(items: list[dict]) -> None:
    HISTORY_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def add(items: list[dict], idea: dict, image: str, pin_id: str = "", publish_at: str = "") -> None:
    items.append({
        "title": idea["title"],
        "query": idea["product_search"],
        "asin": idea.get("asin", ""),
        "board": idea["board"],
        "image": image,
        "pin_id": pin_id,
        "publish_at": publish_at,
        "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    })


def recent_titles(items: list[dict], n: int = 150) -> list[str]:
    return [i["title"] for i in items[-n:]]


def asin_counts(items: list[dict]) -> dict[str, int]:
    """How many pins each product already got, so new pins spread over all products."""
    counts: dict[str, int] = {}
    for i in items:
        if i.get("asin"):
            counts[i["asin"]] = counts.get(i["asin"], 0) + 1
    return counts
