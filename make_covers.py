r"""Make the hub covers (800x400, 2:1, no text) from the hub's own source
copies in sources/, as listed in a covers file (default covers.json).

Usage:
    python make_covers.py                          # all covers of covers.json -> docs/covers/
    python make_covers.py krab elk                 # only these ids
    python make_covers.py --import                 # first copy each missing 'origin' from Mods\ into sources/
    python make_covers.py --config prove/covers-prove.json --out prove
                                                   # trials: another covers file, another folder

Entry fields (all but source/origin optional):
    source, origin   hub copy in sources/ and where it came from (path under Mods\)
    crop             [x0, y0, x1, y1] in source pixels, before anything else
    clean            {"fill": [[x0, y0, x1, y1, [r, g, b]], ...],
                      "copy": [[x0, y0, x1, y1, dx, dy], ...],
                      "lines": [{"points": [[x, y], ...], "width": 5}, ...]}
                     in source pixels, applied before crop: fill paints a
                     rectangle; copy pastes the rectangle at (dx, dy) (to
                     hide UI under a patch of nearby background); lines
                     are erased by interpolating each row between the
                     nearest pixels left and right of the stroke
    center           [x, y] of the 2:1 crop, 0..1 (0 = left/top)
    pixel            nearest-neighbour scaling (pixel art)
    overlays         [{source, origin, crop, box: [x, y, width], radius, shadow, border}]
                     UI screenshots pasted on top; box in fractions of the cover

Needs Pillow and numpy.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

HERE = Path(__file__).resolve().parent
MODS = HERE.parent             # E:\Giochi\KSP\Mods
SOURCES = HERE / "sources"
SIZE = (800, 400)


def import_source(name, origin, do_import):
    """Path of sources/<name>, copied from Mods/<origin> first if asked and missing."""
    src = SOURCES / name
    if do_import and not src.exists():
        if not (MODS / origin).is_file():
            print(f"cannot import sources/{name}: origin '{origin}' not found")
            return src
        shutil.copy2(MODS / origin, src)
        print(f"imported {origin} -> sources/{name}")
    return src


def load(src, crop=None):
    im = Image.open(src).convert("RGB")
    return im.crop(tuple(crop)) if crop else im


def clean(im, spec):
    for x0, y0, x1, y1, dx, dy in spec.get("copy", []):
        im.paste(im.crop((x0, y0, x1, y1)), (dx, dy))
    draw = ImageDraw.Draw(im)
    for x0, y0, x1, y1, color in spec.get("fill", []):
        draw.rectangle((x0, y0, x1, y1), fill=tuple(color))
    lines = spec.get("lines", [])
    if not lines:
        return im
    mask_img = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask_img)
    for ln in lines:
        pts = [tuple(p) for p in ln["points"]]
        md.line(pts, fill=255, width=ln.get("width", 5), joint="curve")
    a = np.asarray(im).astype(np.float32)
    mask = np.asarray(mask_img) > 0
    for y in np.nonzero(mask.any(axis=1))[0]:
        row, m = a[y], mask[y]
        xs = np.nonzero(m)[0]
        # runs of masked pixels on this row
        breaks = np.nonzero(np.diff(xs) > 1)[0]
        starts = np.r_[xs[0], xs[breaks + 1]]
        ends = np.r_[xs[breaks], xs[-1]]
        for s, e in zip(starts, ends):
            left = row[max(s - 1, 0)]
            right = row[min(e + 1, len(row) - 1)]
            n = e - s + 2
            for i, x in enumerate(range(s, e + 1), start=1):
                row[x] = left + (right - left) * i / n
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def paste_overlay(cover, ov, ui):
    """Paste a UI screenshot on the cover: box = [x, y, width] as fractions of
    the cover, rounded corners, thin border and a soft drop shadow."""
    x, y, w = ov["box"]
    W, H = cover.size
    tw = round(W * w)
    th = round(ui.height * tw / ui.width)
    ui = ui.resize((tw, th), Image.LANCZOS)
    px, py = round(W * x), round(H * y)
    r = ov.get("radius", 6)
    mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, tw - 1, th - 1), r, fill=255)
    shadow = Image.new("L", cover.size, 0)
    off = ov.get("shadow", 8)
    shadow.paste(mask, (px + off // 2, py + off))
    shadow = shadow.filter(ImageFilter.GaussianBlur(off))
    cover.paste(Image.new("RGB", cover.size, (0, 0, 0)), (0, 0),
                shadow.point(lambda v: int(v * 0.7)))
    cover.paste(ui, (px, py), mask)
    ImageDraw.Draw(cover).rounded_rectangle((px, py, px + tw - 1, py + th - 1), r,
                                            outline=tuple(ov.get("border", [90, 100, 120])), width=1)
    return cover


def option(argv, name, default):
    if name in argv:
        i = argv.index(name)
        val = argv[i + 1]
        del argv[i:i + 2]
        return val
    return default


def main(argv):
    argv = list(argv)
    config = HERE / option(argv, "--config", "covers.json")
    out = HERE / option(argv, "--out", "docs/covers")
    do_import = "--import" in argv
    only = [a for a in argv if not a.startswith("--")]
    cfg = json.loads(config.read_text(encoding="utf-8"))["covers"]
    SOURCES.mkdir(exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    for cid, c in cfg.items():
        if only and cid not in only:
            continue
        src = import_source(c["source"], c["origin"], do_import)
        if not src.exists():
            print(f"{cid}: missing sources/{c['source']} (run with --import)")
            continue
        im = load(src)
        if "clean" in c:
            im = clean(im, c["clean"])
        if c.get("crop"):
            im = im.crop(tuple(c["crop"]))
        resample = Image.NEAREST if c.get("pixel") else Image.LANCZOS
        cx, cy = c.get("center", [0.5, 0.5])
        cover = ImageOps.fit(im, SIZE, resample, centering=(cx, cy))
        for ov in c.get("overlays", []):
            osrc = import_source(ov["source"], ov["origin"], do_import)
            if not osrc.exists():
                print(f"{cid}: missing overlay sources/{ov['source']} (run with --import)")
                continue
            cover = paste_overlay(cover, ov, load(osrc, ov.get("crop")))
        # Other extensions of the same id would shadow this one in build.py.
        for ext in (".webp", ".png"):
            (out / f"{cid}{ext}").unlink(missing_ok=True)
        cover.save(out / f"{cid}.jpg", quality=86)
        note = "  (upscaled)" if im.width < SIZE[0] or im.height < SIZE[1] else ""
        print(f"{cid:24} {im.width}x{im.height} -> {out.relative_to(HERE)}/{cid}.jpg{note}")


if __name__ == "__main__":
    main(sys.argv[1:])
