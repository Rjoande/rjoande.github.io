"""Forum banners (200x100) for the "You may also like..." sections, from the hub covers.

    python make_banners.py                 # all banners in banners.json
    python make_banners.py krab elk        # only these ids
    python make_banners.py --out prove/banners

Each banner is docs/covers/<id>.jpg scaled to 200x100, darkened by a black gradient at the
bottom, with the title in white and the optional subtitle in orange (banners.json). Square
corners. Drawn at 4x and scaled down. Published at https://rjoande.github.io/banners/<id>.png:
the threads link these URLs, so ids and paths must stay stable.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
K = 4
W, H = 200 * K, 100 * K
BOLD = "C:/Windows/Fonts/segoeuib.ttf"
SEMI = "C:/Windows/Fonts/seguisb.ttf"
BLACK = (8, 11, 18)
WHITE = (255, 255, 255)
ORANGE = (242, 165, 65)


def fit(d, text, path, maxw, start):
    sz = start
    while sz > 8 * K and d.textlength(text, font=ImageFont.truetype(path, sz)) > maxw:
        sz -= K // 2
    return ImageFont.truetype(path, sz)


def banner(cid, title, sub):
    c = Image.open(HERE / "docs" / "covers" / f"{cid}.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    lines = title.split("\n")
    top = 0.22 if (sub or len(lines) > 1) else 0.36
    g = Image.new("L", (1, H))
    for y in range(H):
        t = max(0.0, (y / H - top) / (1 - top))
        g.putpixel((0, y), int(245 * min(1, t ** 0.6)))
    c = Image.composite(Image.new("RGB", (W, H), BLACK), c, g.resize((W, H)))
    d = ImageDraw.Draw(c)
    pad = 9 * K
    ft = min((fit(d, t, BOLD, W - 2 * pad, 19 * K) for t in lines), key=lambda f: f.size)
    fs = fit(d, sub, SEMI, W - 2 * pad, 12 * K) if sub else None
    ys = H - pad - (12 * K if sub else 0)
    lh = int(ft.size * 1.05)

    def draw(dr, title_fill, sub_fill):
        for i, t in enumerate(lines):
            dr.text((pad, ys - (len(lines) - 1 - i) * lh), t, font=ft, fill=title_fill, anchor="ls")
        if sub:
            dr.text((pad, H - pad), sub, font=fs, fill=sub_fill, anchor="ls")

    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw(ImageDraw.Draw(shadow), (0, 0, 0, 200), (0, 0, 0, 200))
    c = Image.alpha_composite(c.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(2 * K)))
    draw(ImageDraw.Draw(c), WHITE, ORANGE)
    return c.convert("RGB").resize((200, 100), Image.LANCZOS)


def main(argv):
    out = HERE / "docs" / "banners"
    if "--out" in argv:
        i = argv.index("--out")
        out = HERE / argv[i + 1]
        del argv[i:i + 2]
    out.mkdir(parents=True, exist_ok=True)
    labels = json.loads((HERE / "banners.json").read_text(encoding="utf-8"))["banners"]
    ids = argv or list(labels)
    for cid in ids:
        if cid not in labels:
            print(f"{cid}: not in banners.json")
            continue
        if not (HERE / "docs" / "covers" / f"{cid}.jpg").is_file():
            print(f"{cid}: no cover in docs/covers/")
            continue
        banner(cid, *labels[cid]).save(out / f"{cid}.png", optimize=True)
        print(f"{cid:24} -> {out.relative_to(HERE)}/{cid}.png")


if __name__ == "__main__":
    main(sys.argv[1:])
