"""Headers (1200x300) for the top of the forum threads and of the READMEs.

    python make_headers.py                 # all headers in headers.json -> docs/headers/
    python make_headers.py krab elk        # only these ids
    python make_headers.py --config prove/x.json --out prove/headers     # trials

Dark background on the left with the title in white and the optional subtitle in orange (same
texts as the banners, banners.json); on the right the cover source, fading into the background, so the subject is never under the title. Entry fields: see the note
in headers.json; "overlays" (rare: only if the window is the mod itself) = [{source, crop, box}].
In a trials file an entry may also set "id" (which mod's texts to use).
Published at https://rjoande.github.io/headers/<id>.jpg: ids and paths must stay stable.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
W, H = 1200, 300
BG = (8, 11, 18)
WHITE = (255, 255, 255)
ORANGE = (242, 165, 65)
BOLD = "C:/Windows/Fonts/segoeuib.ttf"
SEMI = "C:/Windows/Fonts/seguisb.ttf"


def load_json(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def fit(d, text, path, maxw, sz):
    while sz > 16 and d.textlength(text, font=ImageFont.truetype(path, sz)) > maxw:
        sz -= 1
    return ImageFont.truetype(path, sz)


def paste_window(im, ov):
    """Mod window over the picture: box = [x, y, width] in header pixels; it may run off the edge."""
    ui = Image.open(HERE / "sources" / ov["source"]).convert("RGB")
    if ov.get("crop"):
        ui = ui.crop(tuple(ov["crop"]))
    x, y, tw = ov["box"]
    ui = ui.resize((tw, round(ui.height * tw / ui.width)), Image.LANCZOS)
    shape = Image.new("L", ui.size, 0)
    ImageDraw.Draw(shape).rounded_rectangle((0, 0, ui.width - 1, ui.height - 1), 6, fill=255)
    shadow = Image.new("L", (W, H), 0)
    shadow.paste(shape, (x + 4, y + 8))
    im.paste((0, 0, 0), (0, 0, W, H), shadow.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.7)))
    im.paste(ui, (x, y), shape)
    ImageDraw.Draw(im).rounded_rectangle((x, y, x + ui.width - 1, y + ui.height - 1), 6, outline=(90, 100, 120))


def header(source, pixel, title, sub, o):
    src = Image.open(HERE / "sources" / source).convert("RGB")
    if o.get("crop"):
        src = src.crop(tuple(o["crop"]))
    x0 = o.get("x0", 400)
    w = W - x0
    pic = ImageOps.fit(src, (w, H), Image.NEAREST if pixel else Image.LANCZOS,
                       centering=(o.get("cx", 0.5), o.get("cy", 0.5)))
    fade = o.get("fade", 330)
    mask = Image.new("L", (w, 1))
    for x in range(w):
        t = min(1, x / fade)
        mask.putpixel((x, 0), int(255 * t * t * (3 - 2 * t)))
    im = Image.new("RGB", (W, H), BG)
    im.paste(pic, (x0, 0), mask.resize((w, H)))
    for ov in o.get("overlays", []):
        paste_window(im, ov)

    def text(d, title_fill, sub_fill):
        d.text((44, 160 if sub else 172), title, font=fit(d, title, BOLD, 600, 60), fill=title_fill, anchor="ls")
        if sub:
            d.text((46, 208), sub, font=fit(d, sub, SEMI, 600, 32), fill=sub_fill, anchor="ls")

    shadow = Image.new("L", (W, H), 0)
    text(ImageDraw.Draw(shadow), 230, 230)
    im.paste((0, 0, 0), (0, 0, W, H), shadow.filter(ImageFilter.GaussianBlur(8)))
    text(ImageDraw.Draw(im), WHITE, ORANGE)
    return im


def option(argv, name, default):
    if name in argv:
        i = argv.index(name)
        val = argv[i + 1]
        del argv[i:i + 2]
        return val
    return default


def main(argv):
    argv = list(argv)
    cfg = load_json(option(argv, "--config", "headers.json"))["headers"]
    out = HERE / option(argv, "--out", "docs/headers")
    out.mkdir(parents=True, exist_ok=True)
    covers = load_json("covers.json")["covers"]
    labels = load_json("banners.json")["banners"]
    for key in argv or list(cfg):
        if key not in cfg:
            print(f"{key}: not in the headers file")
            continue
        o = cfg[key]
        mod = o.get("id", key)
        # A mod without a cover or a banner yet (a preview, e.g. Fishbowl) sets its own
        # "source" and "title" (and "sub") in the headers file.
        cover = covers.get(mod, {})
        source = o.get("source", cover.get("source"))
        title, sub = (o["title"], o.get("sub")) if "title" in o else labels[mod]
        if not source or not (HERE / "sources" / source).is_file():
            print(f"{key}: missing sources/{source}")
            continue
        header(source, cover.get("pixel"), title, sub, o).save(
            out / f"{key}.jpg", quality=86, optimize=True)
        shown = out.relative_to(HERE).as_posix() if out.is_relative_to(HERE) else out.as_posix()
        print(f"{key:24} -> {shown}/{key}.jpg")


if __name__ == "__main__":
    main(sys.argv[1:])
