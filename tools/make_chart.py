#!/usr/bin/env python3
"""Make a diagram background (PNG) for one news-reel scene.

The PNG is meant to be passed as the scene's "image" to daily-reel's build_reel.py.
build_reel.py cover-crops the image to 1188x2112, pans it slowly, and puts the telop
in the lower-middle (about 66% height) on a dark band. So the diagram sits in the
upper half and the rest of the canvas is the same gradient as a text-only scene.

Usage:
    python3 make_chart.py chart.json out.png

chart.json (one of three types):
  {"type": "change", "part": "special", "label": "政策金利",
   "before": "0.5%", "after": "0.75%", "delta": "+0.25%", "direction": "up"}
  {"type": "bars", "part": "special", "label": "自社株買いの規模",
   "items": [{"name": "去年", "value": 0.8, "text": "0.8兆円"},
             {"name": "今回", "value": 2.2, "text": "2.2兆円"}],
   "highlight": 1}
  {"type": "big", "part": "special", "label": "ホンダ新社長", "value": "49歳",
   "sub": "歴代でも若い起用"}
"direction": "up" (red) / "down" (blue) / "flat". "highlight": index of the bar to color.
"part" picks the same gradient as build_reel.py (hook / empathy / special / closing).
Only put numbers confirmed by reliable reports into a chart.
"""
import json, os, sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CW, CH = 1188, 2112          # build_reel.py renders backgrounds at W*1.10 x H*1.10
SAFE_X0, SAFE_X1 = 200, 988   # centred in the always-visible area while panning (pan moves up to 108px / 192px)
CARD_Y0, CARD_Y1 = 260, 1040  # keep clear of the telop band at ~66% of the frame

FONT_CANDIDATES = [
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
    ("/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc", 0),
    ("C:/Windows/Fonts/YuGothB.ttc", 0),
]
PALETTE = {  # same as build_reel.py
    "hook":    ((20, 20, 35), (90, 30, 70)),
    "empathy": ((25, 45, 70), (60, 110, 140)),
    "special": ((70, 40, 20), (190, 120, 50)),
    "closing": ((20, 30, 30), (40, 100, 90)),
}
# light colors on a dark see-through card, so the diagram blends with the gradient
UP, DOWN, FLAT = (255, 120, 105), (120, 185, 255), (230, 230, 230)
YELLOW, INK, WHITE, GRAY = (255, 225, 60), (25, 25, 30), (255, 255, 255), (205, 200, 195)
DIM = (255, 255, 255, 90)  # non-highlighted bars


def font(size):
    for path, idx in FONT_CANDIDATES:
        if os.path.exists(path):
            return ImageFont.truetype(path, size, index=idx)
    sys.exit("Japanese font not found. Install fonts-noto-cjk.")


def fit_font(text, size, max_w, min_size=40):
    while size > min_size and font(size).getlength(text) > max_w:
        size -= 4
    return font(size)


def gradient(part):
    top, bottom = PALETTE.get(part, PALETTE["special"])
    t = np.linspace(0, 1, CH)[:, None, None]
    arr = (np.array(top) * (1 - t) + np.array(bottom) * t).astype(np.uint8)
    return Image.fromarray(np.repeat(arr, CW, axis=1), "RGB")


def center_text(d, cx, y, text, fnt, fill, **kw):
    w = fnt.getlength(text)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill, **kw)


def card(img):
    """Dark see-through rounded card with a faint light edge (drawn on an RGBA layer)."""
    sh = Image.new("L", (CW, CH), 0)
    ImageDraw.Draw(sh).rounded_rectangle([SAFE_X0, CARD_Y0 + 14, SAFE_X1, CARD_Y1 + 14], 48, fill=70)
    img.paste((0, 0, 0), (0, 0, CW, CH), sh.filter(ImageFilter.GaussianBlur(26)))
    layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([SAFE_X0, CARD_Y0, SAFE_X1, CARD_Y1], 48, fill=(0, 0, 0, 105),
                        outline=(255, 255, 255, 70), width=3)
    return layer, d


def label_pill(d, text):
    fnt = fit_font(text, 60, SAFE_X1 - SAFE_X0 - 160)
    tw = fnt.getlength(text)
    cx = (SAFE_X0 + SAFE_X1) / 2
    x0, x1 = cx - tw / 2 - 44, cx + tw / 2 + 44
    d.rounded_rectangle([x0, CARD_Y0 + 50, x1, CARD_Y0 + 150], 50, fill=YELLOW + (240,))
    center_text(d, cx, CARD_Y0 + 62, text, fnt, INK)


def draw_change(d, c):
    col = {"up": UP, "down": DOWN}.get(c.get("direction", "flat"), FLAT)
    cx = (SAFE_X0 + SAFE_X1) / 2
    inner = SAFE_X1 - SAFE_X0 - 120
    # before (small, gray), arrow down, after (big, colored), delta badge
    fb = fit_font(c["before"], 92, inner - 120)
    tb = fb.getlength(c["before"])
    d.text((cx - tb / 2 - 70, CARD_Y0 + 222), "前", font=font(46), fill=GRAY)
    center_text(d, cx + 30, CARD_Y0 + 190, c["before"], fb, GRAY)
    ay0, ay1 = CARD_Y0 + 320, CARD_Y0 + 410
    d.line([cx, ay0, cx, ay1 - 30], fill=col, width=22)
    d.polygon([(cx - 46, ay1 - 40), (cx + 46, ay1 - 40), (cx, ay1 + 10)], fill=col)
    fa = fit_font(c["after"], 160, inner)
    center_text(d, cx, CARD_Y0 + 420, c["after"], fa, col, stroke_width=5, stroke_fill=INK)
    if c.get("delta"):
        fd = fit_font(c["delta"], 76, inner - 100)
        tw = fd.getlength(c["delta"])
        by = CARD_Y1 - 140
        d.rounded_rectangle([cx - tw / 2 - 44, by, cx + tw / 2 + 44, by + 118], 36, fill=col)
        center_text(d, cx, by + 10, c["delta"], fd, INK)


def draw_bars(d, c):
    items = c["items"][:4]
    hi = c.get("highlight", len(items) - 1)
    vmax = max(float(it["value"]) for it in items) or 1.0
    n = len(items)
    x0, x1 = SAFE_X0 + 70, SAFE_X1 - 70
    slot = (x1 - x0) / n
    bw = min(170, slot * 0.6)
    base_y, top_y = CARD_Y1 - 140, CARD_Y0 + 300
    d.line([x0 - 20, base_y, x1 + 20, base_y], fill=(255, 255, 255, 140), width=5)
    for k, it in enumerate(items):
        cx = x0 + slot * (k + 0.5)
        h = max(12, (base_y - top_y) * float(it["value"]) / vmax)
        col = YELLOW if k == hi else DIM
        d.rounded_rectangle([cx - bw / 2, base_y - h, cx + bw / 2, base_y], 18, fill=col)
        ft = fit_font(it.get("text", str(it["value"])), 64, slot - 10)
        center_text(d, cx, base_y - h - 84, it.get("text", str(it["value"])), ft,
                    YELLOW if k == hi else WHITE)
        fn = fit_font(it["name"], 50, slot - 10)
        center_text(d, cx, base_y + 22, it["name"], fn, WHITE)


def draw_big(d, c):
    cx = (SAFE_X0 + SAFE_X1) / 2
    fv = fit_font(c["value"], 240, SAFE_X1 - SAFE_X0 - 120)
    vy = CARD_Y0 + 260
    # yellow number with a thin yellow underline, like the telop style
    tw = fv.getlength(c["value"])
    uy = vy + fv.size * 1.12
    d.rounded_rectangle([cx - tw / 2, uy, cx + tw / 2, uy + 14], 7, fill=YELLOW + (200,))
    center_text(d, cx, vy, c["value"], fv, YELLOW, stroke_width=6, stroke_fill=INK)
    if c.get("sub"):
        fs = fit_font(c["sub"], 64, SAFE_X1 - SAFE_X0 - 120)
        center_text(d, cx, CARD_Y1 - 170, c["sub"], fs, GRAY)


def make(c, out):
    img = gradient(c.get("part", "special"))
    layer, d = card(img)
    if c.get("label"):
        label_pill(d, c["label"])
    {"change": draw_change, "bars": draw_bars, "big": draw_big}[c["type"]](d, c)
    img = Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")
    img.save(out)
    return out


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    print(make(spec, sys.argv[2]))
