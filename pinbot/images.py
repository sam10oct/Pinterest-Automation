"""Creates 1000x1500 Pinterest pin images: photo background + bold text overlay."""
import base64
import io
import random
import time
import re
from pathlib import Path

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import ASSETS, IMAGES, env

FONT_URLS = {
    "bold": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Bold.ttf",
    "regular": "https://github.com/google/fonts/raw/main/ofl/poppins/Poppins-Medium.ttf",
}
SYSTEM_FONTS = {
    "bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf",
             "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"],
    "regular": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"],
}
_used_photo_ids: set[int] = set()


def _font(kind: str, size: int) -> ImageFont.FreeTypeFont:
    local = ASSETS / f"Poppins-{kind}.ttf"
    if not local.exists():
        try:
            r = requests.get(FONT_URLS[kind], timeout=30)
            r.raise_for_status()
            local.write_bytes(r.content)
        except Exception:
            pass
    for path in [local, *SYSTEM_FONTS[kind]]:
        if Path(path).exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size=size)


def _pexels_photo(query: str, w: int, h: int) -> Image.Image | None:
    key = env("PEXELS_API_KEY")
    if not key:
        return None
    try:
        r = requests.get("https://api.pexels.com/v1/search", headers={"Authorization": key},
                         params={"query": query, "orientation": "portrait", "per_page": 30}, timeout=30)
        r.raise_for_status()
        photos = [p for p in r.json().get("photos", []) if p["id"] not in _used_photo_ids]
        if not photos:
            return None
        photo = random.choice(photos[:15])
        _used_photo_ids.add(photo["id"])
        img = requests.get(photo["src"]["large2x"], timeout=60).content
        return Image.open(io.BytesIO(img)).convert("RGB")
    except Exception as e:
        print(f"  Pexels error: {e}")
        return None


# Photos tagged with any of these are never used (people, dirty/ugly places, off-niche).
BANNED_TAGS = {
    "woman", "women", "girl", "man", "men", "boy", "person", "people", "model", "child", "kid",
    "baby", "portrait", "face", "fashion", "beauty", "hair", "body", "toilet", "urinal", "graffiti",
    "dirty", "abandoned", "ruin", "decay", "grunge", "horror", "dark", "night", "halloween",
    "food", "drink", "animal", "dog", "cat", "car", "street", "nature", "landscape", "sky", "beach",
    "trash", "garbage", "waste", "rubbish", "recycling", "dumpster", "outdoor", "outdoors", "garden",
    "isolated", "transparent", "png", "cutout", "vegetable", "cucumber", "pickle", "bean", "coffee bean",
}
# A photo must have at least one of these tags, so it shows the inside of a home.
INDOOR_TAGS = {"interior", "room", "home", "house", "apartment", "bedroom", "bathroom", "kitchen",
               "living", "furniture", "decor", "decoration", "design", "pantry", "shelf", "bed", "sofa"}
# Words that say nothing about WHAT is in the photo, so they don't count as a match.
FILLER = {"ideas", "idea", "decor", "best", "budget", "buy", "set", "aesthetic", "finds", "interior",
          "modern", "cozy", "cute", "under", "home", "the", "to", "for", "and", "with", "of", "a"}
_ROOMS = ["bedroom", "living room", "kitchen", "bathroom", "pantry"]
_last_vision = 0.0


def _stem(word: str) -> str:
    return word.lower().rstrip("s")


_BANNED = {_stem(b) for b in BANNED_TAGS}
_INDOOR = {_stem(t) for t in INDOOR_TAGS}


def _key_words(query: str) -> list[str]:
    return [_stem(w) for w in re.findall(r"[a-zA-Z]+", query) if w.lower() not in FILLER]


def _good_hits(hits: list[dict], keys: list[str]) -> list[dict]:
    """Keeps photos whose tags mention the subject and nothing banned, best matches first."""
    scored = []
    for p in hits:
        if p["id"] in _used_photo_ids:
            continue
        tags = {_stem(t) for t in re.findall(r"[a-zA-Z]+", p.get("tags", ""))}
        if tags & _BANNED or not tags & _INDOOR:
            continue
        score = sum(k in tags for k in keys)
        if score:
            scored.append((score, random.random(), p))
    scored.sort(key=lambda s: (-s[0], s[1]))  # best score first, random order within a score
    return [p for _, _, p in scored]


def _vision_ok(image_bytes: bytes, subject: str) -> bool:
    """Asks Gemini (free) whether the photo really shows the subject. If Gemini fails, trust the tags."""
    global _last_vision
    key = env("GEMINI_API_KEY")
    if not key:
        return True
    wait = 4.5 - (time.time() - _last_vision)  # stay under the free 15 requests/minute limit
    if wait > 0:
        time.sleep(wait)
    _last_vision = time.time()
    prompt = (f"This photo is for a Pinterest home decor pin about '{subject}'.\n"
              f"Line 1: name the main thing in the photo in max 6 words.\n"
              f"Line 2: write YES only if a '{subject}' (or the room where it belongs, with it clearly "
              f"visible) is the main thing, the photo is clean and attractive, and there are no people. "
              f"Otherwise write NO.")
    body = {"contents": [{"parts": [
        {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(image_bytes).decode()}},
        {"text": prompt}]}]}
    for attempt in range(3):  # Gemini is often busy for a few seconds - wait and retry
        for model in ("gemini-flash-lite-latest", "gemini-3.5-flash-lite"):
            try:
                r = requests.post("https://generativelanguage.googleapis.com/v1beta/models/"
                                  f"{model}:generateContent", params={"key": key}, json=body, timeout=20)
                if r.status_code != 200:
                    continue
                text = r.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
                return text.splitlines()[-1].strip(" *.:").upper().endswith("YES")
            except Exception:
                continue
        time.sleep(8 * (attempt + 1))
    print("  (Gemini busy - using photo tags only)")
    return True


def _pixabay_search(key: str, query: str) -> list[dict]:
    r = requests.get("https://pixabay.com/api/", timeout=30, params={
        "key": key, "q": query[:100], "image_type": "photo", "orientation": "vertical",
        "safesearch": "true", "per_page": 50, "order": "popular"})
    r.raise_for_status()
    return r.json().get("hits", [])


def _pixabay_photo(query: str, subject: str, board: str = "") -> Image.Image | None:
    key = env("PIXABAY_API_KEY")
    if not key:
        return None
    keys = _key_words(query) or _key_words(subject)
    if not keys:
        return None
    # Try the full subject first, then shorter searches, then just the room.
    searches = [(" ".join(keys[:3]), keys), (" ".join(keys[-2:]), keys), (keys[-1], keys)]
    # Last try: a nice photo of the room this pin belongs to (from its words or its board).
    room = next((r for r in _ROOMS if r in f"{query} {subject} {board}".lower()), "living room")
    searches.append((f"{room} interior", _key_words(room)))
    tried = set()
    checks = 0
    try:
        for q, match_keys in searches:
            if q in tried:
                continue
            tried.add(q)
            for p in _good_hits(_pixabay_search(key, q), match_keys)[:3]:
                if checks >= 6:  # keep each pin fast; a plain background beats a wrong photo
                    print(f"  no matching photo for '{subject}' - using plain background")
                    return None
                checks += 1
                _used_photo_ids.add(p["id"])
                preview = requests.get(p["webformatURL"], timeout=60).content
                if not _vision_ok(preview, subject):
                    print(f"  skipped photo {p['id']} (does not match '{subject}')")
                    continue
                img = requests.get(p["largeImageURL"], timeout=60).content
                return Image.open(io.BytesIO(img)).convert("RGB")
    except Exception as e:
        print(f"  Pixabay error: {e}")
    return None


def _photo(query: str, subject: str, w: int, h: int, board: str = "") -> Image.Image | None:
    """Pexels first (if you have a key), then Pixabay, else None (gradient background)."""
    return _pexels_photo(query, w, h) or _pixabay_photo(query, subject, board)


def _cover(img: Image.Image, w: int, h: int) -> Image.Image:
    scale = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * scale) + 1, int(img.height * scale) + 1), Image.LANCZOS)
    left, top = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((left, top, left + w, top + h))


def _gradient_bg(w: int, h: int, color: str) -> Image.Image:
    base = Image.new("RGB", (w, h), color)
    top = Image.new("RGB", (w, h), "#F4EDE4")
    mask = Image.linear_gradient("L").resize((w, h))
    return Image.composite(base, top, mask)


def _wrap(draw, text: str, font, max_w: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for word in words:
        test = f"{cur} {word}".strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def make_pin(idea: dict, cfg: dict, filename: str) -> Path:
    style = cfg["pin_style"]
    w, h = style["width"], style["height"]
    accent = random.choice(style["accent_colors"])

    query = idea.get("image_query", idea["product_search"])
    # A pin about one exact product: stock sites never have that product, so look for a nice
    # photo of the room/setting it belongs in instead of the product itself.
    subject = query if idea.get("asin") else idea["product_search"]
    photo = _photo(query, subject, w, h, idea.get("board", ""))
    canvas = _cover(photo, w, h) if photo else _gradient_bg(w, h, accent)
    draw = ImageDraw.Draw(canvas)

    # headline card in the middle-upper area
    headline = idea["overlay_text"].upper()
    size = 92
    while size > 48:
        font = _font("bold", size)
        lines = _wrap(draw, headline, font, w - 200)
        if len(lines) <= 4:
            break
        size -= 6
    line_h = int(size * 1.15)
    sub_font = _font("regular", 40)
    card_h = len(lines) * line_h + 150
    card_top = int(h * 0.30) - card_h // 2 if photo else (h - card_h) // 2
    card_top = max(60, card_top)
    card = (60, card_top, w - 60, card_top + card_h)

    if photo:  # soft shadow behind card
        shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle(
            (card[0] + 8, card[1] + 12, card[2] + 8, card[3] + 12), 36, fill=(0, 0, 0, 110))
        canvas = Image.alpha_composite(canvas.convert("RGBA"),
                                       shadow.filter(ImageFilter.GaussianBlur(14))).convert("RGB")
        draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(card, 36, fill=accent)
    draw.rounded_rectangle((card[0], card[1] + 14, card[2], card[3]), 36, fill="#FFFDF9")

    y = card[1] + 60
    for line in lines:
        tw = draw.textlength(line, font=font)
        draw.text(((w - tw) / 2, y), line, font=font, fill="#1F1F1F")
        y += line_h
    sub = idea.get("subtitle", "").upper()
    if sub:
        tw = draw.textlength(sub, font=sub_font)
        draw.text(((w - tw) / 2, y + 10), sub, font=sub_font, fill=accent)

    # bottom CTA button + brand
    btn_font = _font("bold", 38)
    btn_text = "TAP TO SHOP"
    bw = draw.textlength(btn_text, font=btn_font) + 90
    bx, by = (w - bw) / 2, h - 210
    draw.rounded_rectangle((bx, by, bx + bw, by + 84), 42, fill=accent)
    draw.text((bx + 45, by + 18), btn_text, font=btn_font, fill="white")
    brand_font = _font("regular", 30)
    brand = cfg.get("brand_name", "")
    tw = draw.textlength(brand, font=brand_font)
    draw.rounded_rectangle(((w - tw) / 2 - 20, h - 100, (w + tw) / 2 + 20, h - 50), 20, fill=(255, 255, 255))
    draw.text(((w - tw) / 2, h - 97), brand, font=brand_font, fill="#333333")

    out = IMAGES / filename
    canvas.save(out, "JPEG", quality=88, optimize=True)
    return out
