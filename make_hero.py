"""Page header image and social preview, from one in-game screenshot.

    python make_hero.py

docs/hero.jpg  2400x600 (4:1), no text: the page draws title and tagline over it in HTML,
               with the gradients in template.html (dark on the left, fade into the page below).
docs/og.jpg    1200x630 preview for shared links (og:image), with the title drawn in.
art/forum-profile-cover.jpg  1920x480 (4:1), same band, no text or gradients: cover photo of the
               user's KSP forum profile (uploaded by hand, not published by Pages).
Source: sources/<HERO["source"]>, a copy of a screenshot from the real install (origin below).
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
HERO = {
    "source": "hero-shuttle-dawn.png",
    "origin": "000_Testbed/risposte/_liberi/MASTER/20261221-install-reale/screenshot1.png",
    "band": [0, 250, 3840, 960],        # x, y, width, height in the source (4:1)
    "og": [700, 120, 3140, 1648],       # x, y, width, height in the source (1200:630)
}
BG = (12, 18, 32)


def font(sz, bold=True):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), sz)


def crop(im, box):
    x, y, w, h = box
    return im.crop((x, y, x + w, y + h))


def og_image(src, data):
    W, H = 1200, 630
    im = crop(src, HERO["og"]).resize((W, H), Image.LANCZOS)
    g = Image.new("L", (W, H))
    px = g.load()
    for x in range(W):
        a = max(0.0, 1 - x / (W * 0.62)) * 0.82
        for y in range(H):
            b = max(0.0, (y - H * 0.55) / (H * 0.45)) * 0.9
            px[x, y] = int(255 * min(1.0, max(a, b)))
    im = Image.composite(Image.new("RGB", (W, H), BG), im, g)
    d = ImageDraw.Draw(im)
    d.text((64, 420), data["title"], font=font(66), fill=(230, 233, 242), anchor="ls")
    d.text((66, 478), f"{data['tagline']} · {len(data['mods'])} mods", font=font(30, False),
           fill=(184, 192, 212), anchor="ls")
    d.text((66, 530), f"{data['owner'].lower()}.github.io", font=font(28), fill=(242, 165, 65), anchor="ls")
    return im


def main():
    import json
    data = json.loads((HERE / "mods.json").read_text(encoding="utf-8"))
    src = Image.open(HERE / "sources" / HERO["source"]).convert("RGB")
    crop(src, HERO["band"]).resize((2400, 600), Image.LANCZOS).save(
        HERE / "docs" / "hero.jpg", quality=82, optimize=True, progressive=True)
    og_image(src, data).save(HERE / "docs" / "og.jpg", quality=85, optimize=True)
    crop(src, HERO["band"]).resize((1920, 480), Image.LANCZOS).save(
        HERE / "art" / "forum-profile-cover.jpg", quality=80, optimize=True, progressive=True)
    print("Written docs/hero.jpg (2400x600), docs/og.jpg (1200x630), art/forum-profile-cover.jpg (1920x480)")


if __name__ == "__main__":
    main()
