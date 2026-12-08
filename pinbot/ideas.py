"""Generates pin ideas (title, description, keywords, product search) with Gemini.

Falls back to a built-in template generator when no GEMINI_API_KEY is set,
so the bot always works for free.
"""
import json
import random
import re
import time

import requests

from .config import env

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
FALLBACK_MODELS = ["gemini-flash-lite-latest", "gemini-3.5-flash-lite"]

PROMPT = """You are a top Pinterest marketer and SEO expert.
Niche: {niche}
Target audience: {audience}
Boards (use EXACTLY one of these names for "board"): {boards}

Create {n} NEW, high-converting Pinterest pin ideas that drive clicks to products in online stores.
Each idea must target something people actively SEARCH for on Pinterest (seasonal trends
for {month} are a plus) and lead naturally to buying a product.

Do NOT repeat or closely copy any of these existing titles:
{avoid}

Return ONLY a JSON array. Each item:
{{
 "title": "SEO pin title, 40-100 chars, keyword first",
 "overlay_text": "big headline on the image, 3-7 words, catchy",
 "subtitle": "short line under headline, max 5 words, NO prices or numbers, e.g. 'Shop the Look', 'Tap to See the Picks'",
 "description": "250-450 chars, natural keywords, benefit-driven, ends with a call to action. No hashtags here.",
 "hashtags": ["4 to 6 relevant hashtags without #"],
 "keywords": ["5 Pinterest search keywords"],
 "board": "one board name from the list",
 "product_search": "specific product search query for an online store, 2-6 words",
 "image_query": "2-3 simple words for a stock photo of the ROOM or furniture (no people, no seasons, no food), e.g. 'cozy bedroom', 'pantry shelves', 'modern bathroom', 'living room sofa'",
 "alt_text": "image description for accessibility, max 200 chars"
}}"""


def _gemini(prompt: str, model: str) -> list[dict]:
    key = env("GEMINI_API_KEY")
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 1.0},
    }
    # If the main model is busy (503) or rate-limited (429), fall back to the lite models.
    models = [model] + [m for m in FALLBACK_MODELS if m != model]
    for m in models:
        for attempt in range(2):
            try:
                r = requests.post(GEMINI_URL.format(model=m), params={"key": key}, json=body, timeout=90)
            except (requests.Timeout, requests.ConnectionError):
                continue  # treat a hang like "busy"
            if r.status_code in (429, 500, 503):
                time.sleep(15 * (attempt + 1))
                continue
            r.raise_for_status()
            text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
            text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
            data = json.loads(text)
            return data if isinstance(data, list) else data.get("ideas", [])
        print(f"  ({m} busy - trying next model)")
    raise RuntimeError("all Gemini models busy - try again later")


# ---------------- Free fallback (no AI key) ----------------
_TOPICS = {
    "Bedroom Decor Ideas": ["boho bedroom decor", "cozy bedroom lighting", "linen bedding set", "bedroom wall art",
                            "neutral bedroom decor", "headboard ideas", "throw pillows bedroom"],
    "Living Room Ideas": ["living room wall decor", "modern coffee table", "cozy throw blanket", "floor lamp living room",
                          "boho living room rug", "faux plants decor", "living room shelf decor"],
    "Kitchen Organization": ["pantry organizer bins", "spice rack organizer", "under sink organizer",
                             "fridge organizer bins", "kitchen drawer organizer", "glass food containers"],
    "Small Space Hacks": ["small apartment storage", "over the door organizer", "foldable storage bins",
                          "under bed storage", "wall mounted shelves", "space saving furniture"],
    "Bathroom Decor": ["bathroom organizer countertop", "bathroom decor set", "shower caddy",
                       "bath mat aesthetic", "bathroom wall shelves", "towel storage"],
    "Cozy Home Aesthetic": ["cozy home decor", "candle warmer lamp", "fairy lights decor", "chunky knit blanket",
                            "aesthetic room decor", "home fragrance diffuser"],
}
_HEADLINES = ["{n} {t} Ideas You'll Love", "{t} Finds That Look Expensive", "Budget {t} Finds",
              "{n} Genius {t} Picks", "The Best {t} to Buy", "{t} Under $50"]


def _fallback(n: int, boards: list[str], avoid: set[str]) -> list[dict]:
    ideas = []
    tries = 0
    while len(ideas) < n and tries < 500:
        tries += 1
        board = random.choice([b for b in boards if b in _TOPICS] or list(_TOPICS))
        topic = random.choice(_TOPICS[board])
        t = topic.title()
        head = random.choice(_HEADLINES).format(n=random.choice([7, 10, 12, 15]), t=t)
        title = f"{head} | {board}"
        if title in avoid:
            continue
        avoid.add(title)
        ideas.append({
            "title": title[:100],
            "overlay_text": head,
            "subtitle": "Shop the Look",
            "description": (f"Looking for {topic} inspiration? These {topic} picks are affordable, "
                            f"easy to style and loved by thousands of shoppers. Save this pin for later "
                            f"and tap to shop the look."),
            "hashtags": [w.replace(" ", "") for w in (topic, "homedecor", "homeinspo", "homefinds")],
            "keywords": [topic, f"{topic} ideas", "home decor", "home finds"],
            "board": board,
            "product_search": topic,
            "image_query": topic,
            "alt_text": f"{t} inspiration",
        })
    return ideas


def generate(cfg: dict, n: int, avoid_titles: list[str]) -> list[dict]:
    boards = [b["name"] for b in cfg["boards"]]
    if not env("GEMINI_API_KEY"):
        print("  (no GEMINI_API_KEY - using free template ideas)")
        return _fallback(n, boards, set(avoid_titles))

    ideas: list[dict] = []
    from datetime import date
    while len(ideas) < n:
        batch = min(10, n - len(ideas))
        prompt = PROMPT.format(niche=cfg["niche"], audience=cfg["audience"], boards=boards, n=batch,
                               month=date.today().strftime("%B"),
                               avoid="\n".join(avoid_titles[-150:] + [i["title"] for i in ideas]) or "(none)")
        try:
            got = _gemini(prompt, cfg.get("gemini_model", "gemini-flash-latest"))
        except Exception as e:  # never stop the whole run because AI failed
            print(f"  Gemini error ({e}); using template ideas for the rest")
            ideas += _fallback(n - len(ideas), boards, set(avoid_titles))
            break
        for idea in got:
            if idea.get("board") not in boards:
                idea["board"] = random.choice(boards)
            if all(k in idea for k in ("title", "description", "product_search")):
                idea.setdefault("overlay_text", idea["title"])
                idea.setdefault("subtitle", "Shop the Look")
                idea.setdefault("image_query", idea["product_search"])
                idea.setdefault("alt_text", idea["title"])
                idea.setdefault("hashtags", [])
                idea.setdefault("keywords", [])
                ideas.append(idea)
    return ideas[:n]
