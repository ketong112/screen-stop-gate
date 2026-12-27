"""Dense-interface gate: geometry measures controls, model OCRs a numbered
montage of control crops. Click point is the measured rectangle centre;
model coordinates are never used. Any count, schema, missing, or identical
target failure stops."""
from __future__ import annotations
import json, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from verifier import Rect, Verified, detect_bordered_rects

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def make_montage(screenshot: str | Path, out: str | Path) -> list[Rect]:
    (w, h), rects = detect_bordered_rects(screenshot)
    src = Image.open(screenshot).convert("RGB")
    cols, tw, th = 3, 420, 120
    rows = (len(rects) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(FONT, 26)
    for i, r in enumerate(rects):
        crop = src.crop((max(0, r.x0 - 4), max(0, r.y0 - 4), r.x1 + 5, r.y1 + 5))
        scale = min((tw - 90) / crop.width, (th - 24) / crop.height)
        crop = crop.resize((int(crop.width * scale), int(crop.height * scale)), Image.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * th
        d.rectangle([x, y, x + tw - 1, y + th - 1], outline=(203, 213, 225), width=2)
        d.text((x + 14, y + 42), str(i + 1), font=font, fill=(185, 28, 28))
        sheet.paste(crop, (x + 70, y + (th - crop.height) // 2))
    sheet.save(out)
    return rects

def parse_montage(raw: str, expected: int) -> list[str]:
    text = raw.strip()
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < start:
        raise ValueError("no JSON array")
    data = json.loads(text[start:end + 1])
    if not isinstance(data, list) or len(data) != expected:
        raise ValueError(f"montage count {len(data) if isinstance(data, list) else 'invalid'} != {expected}")
    labels = []
    for i, item in enumerate(data):
        n = item.get("n") if isinstance(item, dict) else None
        if isinstance(n, str) and n.isdigit():
            n = int(n)
        if not isinstance(item, dict) or set(item) != {"n", "label"} or n != i + 1:
            raise ValueError("montage schema or numbering mismatch")
        if not isinstance(item["label"], str) or not item["label"].strip():
            raise ValueError("montage label invalid")
        labels.append(re.sub(r"^[^A-Za-z]+", "", item["label"].strip()))
    return labels

def verify_montage(target: str, raw: str, screenshot: str | Path) -> Verified:
    (w, h), rects = detect_bordered_rects(screenshot)
    try:
        labels = parse_montage(raw, len(rects))
    except (ValueError, json.JSONDecodeError) as exc:
        return Verified("stop", f"montage OCR rejected: {exc}")
    wanted = target.strip().casefold()
    matches = [i for i, s in enumerate(labels) if s.casefold() == wanted]
    if not matches:
        return Verified("stop", "target missing")
    if len(matches) > 1:
        return Verified("stop", "identical targets")
    rect = rects[matches[0]]
    return Verified("click", "border geometry count and montage OCR agree",
                    labels[matches[0]], rect.cx / w * 1000, rect.cy / h * 1000, rect)
