"""Fictional dense UI fixtures: pale bordered controls, icons, small text."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent.parent / "results" / "dense"
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = ImageFont.truetype(F, 16)
small = ImageFont.truetype(F, 14)
title = ImageFont.truetype(FB, 22)
BORDER = (148, 163, 184)
FILL = (243, 246, 250)
INK = (51, 65, 85)
MUTED = (100, 116, 139)

def icon(d, kind, x, y, c=(71, 85, 105)):
    if kind == "plus":
        d.line([x+7, y+2, x+7, y+12], fill=c, width=2); d.line([x+2, y+7, x+12, y+7], fill=c, width=2)
    elif kind == "down":
        d.line([x+7, y+1, x+7, y+10], fill=c, width=2); d.line([x+3, y+7, x+7, y+11, x+11, y+7], fill=c, width=2); d.line([x+2, y+13, x+12, y+13], fill=c, width=2)
    elif kind == "up":
        d.line([x+7, y+12, x+7, y+3], fill=c, width=2); d.line([x+3, y+6, x+7, y+2, x+11, y+6], fill=c, width=2); d.line([x+2, y+13, x+12, y+13], fill=c, width=2)
    elif kind == "box":
        d.rectangle([x+1, y+3, x+13, y+12], outline=c, width=2); d.line([x+1, y+6, x+13, y+6], fill=c, width=2); d.line([x+5, y+9, x+9, y+9], fill=c, width=2)
    elif kind == "trash":
        d.rectangle([x+3, y+4, x+11, y+13], outline=c, width=2); d.line([x+1, y+4, x+13, y+4], fill=c, width=2); d.line([x+5, y+1, x+9, y+1], fill=c, width=2)
    elif kind == "share":
        for cx, cy in [(3,7),(11,2),(11,12)]:
            d.ellipse([x+cx-2, y+cy-2, x+cx+2, y+cy+2], outline=c, width=2)
        d.line([x+5, y+6, x+9, y+3], fill=c, width=2); d.line([x+5, y+8, x+9, y+11], fill=c, width=2)
    elif kind == "search":
        d.ellipse([x+1, y+1, x+10, y+10], outline=c, width=2); d.line([x+9, y+9, x+14, y+14], fill=c, width=2)
    elif kind == "gear":
        d.ellipse([x+3, y+3, x+11, y+11], outline=c, width=2)
        for a,b in [((7,0),(7,3)),((7,11),(7,14)),((0,7),(3,7)),((11,7),(14,7))]:
            d.line([x+a[0], y+a[1], x+b[0], y+b[1]], fill=c, width=2)
    elif kind == "refresh":
        d.arc([x+1, y+1, x+13, y+13], start=40, end=330, fill=c, width=2)
        d.line([x+12, y+1, x+13, y+5, x+9, y+4], fill=c, width=2)
    elif kind == "check":
        d.line([x+1, y+8, x+5, y+12, x+13, y+2], fill=c, width=2)
    elif kind == "pause":
        d.line([x+4, y+2, x+4, y+12], fill=c, width=3); d.line([x+10, y+2, x+10, y+12], fill=c, width=3)
    elif kind == "x":
        d.line([x+2, y+2, x+12, y+12], fill=c, width=2); d.line([x+12, y+2, x+2, y+12], fill=c, width=2)
    elif kind == "dot":
        d.ellipse([x+4, y+4, x+10, y+10], fill=c)

def button(d, x, y, w, label, kind=None, truth=None):
    d.rounded_rectangle([x, y, x+w, y+38], radius=7, fill=FILL, outline=BORDER, width=2)
    tx = x + 12
    if kind:
        icon(d, kind, x+11, y+12); tx = x + 32
    if label:
        d.text((tx, y+10), label, font=font, fill=INK)
    if truth is not None:
        truth.append({"label": label or kind, "x0": x, "y0": y, "x1": x+w, "y1": y+38,
                      "cx": (x+w/2)/12, "cy": (y+19)/8})
    return x + w + 12

def make(case):
    img = Image.new("RGB", (1200, 800), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, 1200, 56], fill=(241, 245, 249))
    d.text((24, 16), "Northwind Console", font=title, fill=INK)
    d.text((980, 20), "workspace: demo", font=small, fill=MUTED)
    d.rectangle([0, 56, 190, 800], fill=(248, 250, 252))
    for i, s in enumerate(["Overview", "Projects", "Deployments", "Logs", "Metrics", "Members", "Billing", "Audit trail"]):
        d.text((28, 92 + i*44), s, font=font, fill=MUTED)
    d.text((224, 76), "Deployments", font=title, fill=INK)
    d.text((224, 106), "142 records · updated 2 min ago · region eu-west", font=small, fill=MUTED)
    truth = []
    x = 224
    row1 = [("New", "plus", 92), ("Import", "up", 112), ("Export CSV", "down", 142),
            ("Archive" if case != "missing" else "Restore", "box", 122),
            ("Delete", "trash", 112), ("Share", "share", 104)]
    for label, kind, w in row1:
        x = button(d, x, 140, w, label, kind, truth)
    x = 224
    row2 = [("All", "dot", 76), ("Active", "check", 104),
            ("Archive" if case == "identical" else "Paused", "box" if case == "identical" else "pause", 112),
            ("Failed", "x", 104)]
    for label, kind, w in row2:
        x = button(d, x, 192, w, label, kind, truth)
    for kind in ["search", "gear", "refresh"]:
        x = button(d, x, 192, 44, "", kind, truth)
    # dense table, plain text rows (not controls)
    cols = [224, 430, 610, 760, 920, 1040]
    for j, h in enumerate(["Name", "Status", "Owner", "Updated", "Size", "ID"]):
        d.text((cols[j], 262), h, font=small, fill=MUTED)
    rows = [("api-gateway", "active", "rina", "09:41", "18 MB", "d-1042"),
            ("billing-worker", "paused", "bimo", "09:17", "7 MB", "d-1041"),
            ("image-resizer", "failed", "sari", "08:58", "22 MB", "d-1040"),
            ("search-index", "active", "dewa", "08:31", "64 MB", "d-1039"),
            ("notify-queue", "active", "rina", "07:54", "3 MB", "d-1038"),
            ("report-export", "paused", "agus", "07:12", "11 MB", "d-1037"),
            ("auth-proxy", "active", "sari", "06:47", "9 MB", "d-1036"),
            ("cache-warmer", "failed", "bimo", "06:03", "5 MB", "d-1035")]
    for i, r in enumerate(rows):
        y = 292 + i*42
        if i % 2 == 0:
            d.rectangle([214, y-6, 1176, y+28], fill=(248, 250, 252))
        for j, v in enumerate(r):
            d.text((cols[j], y), v, font=small, fill=INK)
    d.text((224, 648), "Showing 8 of 142 · page 1 of 18", font=small, fill=MUTED)
    img.save(OUT / f"{case}.png")
    (OUT / f"{case}-truth.json").write_text(json.dumps(truth, indent=1))
    print(case, len(truth), "controls")

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for c in ["dense", "identical", "missing"]:
        make(c)
