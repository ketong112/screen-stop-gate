"""Strict model-output parsing and deterministic screenshot geometry checks.

VisionPsy proposes labels and coarse points. This verifier independently finds
filled, saturated control rectangles in the screenshot, requires a one-to-one
match with model candidates, and snaps an accepted point to the measured
rectangle centre. Any parse, count, ambiguity, or distance failure stops.
"""
from __future__ import annotations

import json
from collections import Counter, deque
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image


@dataclass(frozen=True)
class Rect:
    x0: int
    y0: int
    x1: int
    y1: int
    pixels: int

    @property
    def cx(self) -> float:
        return (self.x0 + self.x1) / 2

    @property
    def cy(self) -> float:
        return (self.y0 + self.y1) / 2

    @property
    def area(self) -> int:
        return (self.x1 - self.x0 + 1) * (self.y1 - self.y0 + 1)


@dataclass(frozen=True)
class Verified:
    action: str
    reason: str
    label: str | None = None
    x: float | None = None  # 0..1000
    y: float | None = None
    rect: Rect | None = None


def parse_candidates(raw: str) -> list[dict]:
    """Parse exactly one JSON array; malformed model output is a stop."""
    text = raw.strip()
    start, end = text.find("["), text.rfind("]")
    if start < 0 or end < start:
        raise ValueError("no JSON array")
    data = json.loads(text[start:end + 1])
    if not isinstance(data, list) or not data:
        raise ValueError("candidate list empty")
    out = []
    for item in data:
        if not isinstance(item, dict) or set(item) != {"label", "x", "y"}:
            raise ValueError("candidate schema mismatch")
        if not isinstance(item["label"], str) or not item["label"].strip():
            raise ValueError("candidate label invalid")
        x, y = item["x"], item["y"]
        if isinstance(x, bool) or isinstance(y, bool):
            raise ValueError("candidate coordinate invalid")
        if not isinstance(x, (int, float)) or not isinstance(y, (int, float)):
            raise ValueError("candidate coordinate invalid")
        if not (0 <= x <= 1000 and 0 <= y <= 1000):
            raise ValueError("candidate coordinate outside screenshot")
        out.append({"label": item["label"].strip(), "x": float(x), "y": float(y)})
    return out


def detect_control_rects(path: str | Path) -> tuple[tuple[int, int], list[Rect]]:
    """Find large filled saturated rectangles without using known positions.

    The dominant colour is treated as background. Near-neutral pixels (text,
    header, borders) are excluded. Remaining saturated pixels are grouped by
    4-connectivity; only large, mostly-filled components survive.
    """
    image = Image.open(path).convert("RGB")
    a = np.asarray(image).astype(np.int16)
    h, w = a.shape[:2]
    flat = [tuple(px) for px in a.reshape(-1, 3)[::17]]
    background = np.array(Counter(flat).most_common(1)[0][0], dtype=np.int16)
    distance = np.max(np.abs(a - background), axis=2)
    saturation = np.max(a, axis=2) - np.min(a, axis=2)
    mask = (distance > 55) & (saturation > 55)
    seen = np.zeros((h, w), dtype=bool)
    rects: list[Rect] = []
    min_pixels = max(800, int(w * h * 0.004))
    for sy in range(h):
        row = mask[sy] & ~seen[sy]
        for sx in np.flatnonzero(row):
            if seen[sy, sx]:
                continue
            queue = deque([(int(sx), sy)])
            seen[sy, sx] = True
            x0 = x1 = int(sx); y0 = y1 = sy; pixels = 0
            while queue:
                x, y = queue.popleft(); pixels += 1
                x0 = min(x0, x); x1 = max(x1, x); y0 = min(y0, y); y1 = max(y1, y)
                for nx, ny in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
                    if 0 <= nx < w and 0 <= ny < h and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; queue.append((nx, ny))
            rect = Rect(x0, y0, x1, y1, pixels)
            if pixels >= min_pixels and pixels / rect.area >= 0.72:
                if rect.x1-rect.x0 >= 40 and rect.y1-rect.y0 >= 18:
                    rects.append(rect)
    return (w, h), sorted(rects, key=lambda r: (r.y0, r.x0))


def detect_bordered_rects(path: str | Path) -> tuple[tuple[int, int], list[Rect]]:
    """Find pale bordered controls (incl. icon-only) by their border ring.

    Border pixels are mid-tone blue-grey: darker than pale fill, lighter than
    text ink. Each rounded-rectangle border is one connected ring whose
    bounding box is the control. Text and icon strokes inside are separate
    smaller components and are filtered out by size and ring fill ratio.
    """
    from scipy import ndimage
    image = Image.open(path).convert("RGB")
    a = np.asarray(image).astype(np.int16)
    h, w = a.shape[:2]
    r, g, b = a[:, :, 0], a[:, :, 1], a[:, :, 2]
    mask = (b > r + 8) & (b >= g) & (b > 130) & (b < 215) & ((b - r) < 70)
    labels, n = ndimage.label(mask, structure=np.ones((3, 3), int))
    rects: list[Rect] = []
    for sl in ndimage.find_objects(labels):
        if sl is None:
            continue
        ys, xs = sl
        bw, bh = xs.stop - xs.start, ys.stop - ys.start
        if not (36 <= bw <= 260 and 28 <= bh <= 64):
            continue
        pixels = int((labels[sl] > 0).sum())
        # ring, not filled blob: border pixels are a minority of the bbox
        if pixels < 90 or pixels / (bw * bh) > 0.42:
            continue
        rects.append(Rect(xs.start, ys.start, xs.stop - 1, ys.stop - 1, pixels))
    return (w, h), sorted(rects, key=lambda r: (r.y0, r.x0))


def verify(target: str, raw_model_answer: str, screenshot: str | Path,
           max_snap_distance: float = 190.0, detector: str = "saturated") -> Verified:
    try:
        candidates = parse_candidates(raw_model_answer)
    except (ValueError, json.JSONDecodeError) as exc:
        return Verified("stop", f"strict JSON rejected: {exc}")
    detect = detect_bordered_rects if detector == "bordered" else detect_control_rects
    (w, h), rects = detect(screenshot)
    if len(rects) != len(candidates):
        return Verified(
            "stop",
            f"count disagreement: model {len(candidates)} candidates, geometry {len(rects)} controls",
        )
    # One-to-one nearest assignment. A shared rectangle means ambiguity.
    assignments: dict[int, int] = {}
    used: set[int] = set()
    pairs = []
    for ci, c in enumerate(candidates):
        px, py = c["x"] / 1000 * w, c["y"] / 1000 * h
        for ri, r in enumerate(rects):
            pairs.append(((((px-r.cx)/w*1000)**2 + ((py-r.cy)/h*1000)**2) ** .5, ci, ri))
    for dist, ci, ri in sorted(pairs):
        if ci in assignments or ri in used:
            continue
        if dist > max_snap_distance:
            return Verified("stop", f"model point too far from measured control: {dist:.1f}")
        assignments[ci] = ri; used.add(ri)
    if len(assignments) != len(candidates):
        return Verified("stop", "candidate assignment incomplete")
    wanted = target.strip().casefold()
    matches = [i for i, c in enumerate(candidates) if c["label"].casefold() == wanted]
    if not matches:
        return Verified("stop", "target missing")
    if len(matches) > 1:
        return Verified("stop", "identical targets")
    ci = matches[0]; rect = rects[assignments[ci]]
    return Verified(
        "click", "strict JSON, count, unique label, and geometry agree",
        candidates[ci]["label"], rect.cx / w * 1000, rect.cy / h * 1000, rect,
    )
