"""Creates 1000x1500 Pinterest pin images: photo background + bold text overlay."""
import io
import random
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


def _pixabay_photo(query: str) -> Image.Image | None:
    key = env("PIXABAY_API_KEY")
    if not key:
        return None
    try:
        r = requests.get("https://pixabay.com/api/", timeout=30, params={
            "key": key, "q": query[:100], "image_type": "photo", "orientation": "vertical",
            "safesearch": "true", "per_page": 30, "order": "popular"})
        r.raise_for_status()
        hits = [p for p in r.json().get("hits", []) if p["id"] not in _used_photo_ids]
        if not hits and len(query.split()) > 2:  # long AI query found nothing - retry with 2 words
            return _pixabay_photo(" ".join(query.split()[:2]))
        if not hits:
            return None
        photo = random.choice(hits[:15])
        _used_photo_ids.add(photo["id"])
        img = requests.get(photo["largeImageURL"], timeout=60).content
        return Image.open(io.BytesIO(img)).convert("RGB")
    except Exception as e:
        print(f"  Pixabay error: {e}")
        return None


def _photo(query: str, w: int, h: int) -> Image.Image | None:
    """Pexels first (if you have a key), then Pixabay, else None (gradient background)."""
    words = query.split()[:3]
    if "interior" not in words:
        words.append("interior")  # keeps photos to rooms instead of people/food/outdoors
    return _pexels_photo(query, w, h) or _pixabay_photo(" ".join(words))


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

    photo = _photo(idea.get("image_query", idea["product_search"]), w, h)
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
