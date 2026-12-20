# Cover art for JNSQ-Reborn-StockNames: GitHub-style diff of the rename, filling the whole 2:1 cover.
# Lines 3-7 of JNSQ-Reborn/Bodies/Kerbin.cfg (SteamBackup copy) and the hunk header from
# `git diff --no-index -U2` with line 5 renamed: the effect of `@Body[JNSQKerbin] { @name = Kerbin }`
# (JNSQ-Reborn-StockNames 01_StockNames.cfg, line 114). Usage: python make_stocknames_diff.py <out.png>
import sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
S = 2; W, H = 800 * S, 400 * S
TAB = "    "
F = lambda sz: ImageFont.truetype("C:/Windows/Fonts/CascadiaMono.ttf", int(sz * S))
PANEL = (22, 27, 34); BORDER = (48, 54, 61); TXT = (230, 237, 243); MUT = (125, 133, 144)
DEL = (64, 22, 28); DELW = (130, 34, 44); ADD = (18, 54, 33); HUNK = (22, 38, 62); HUNKT = (145, 180, 230)
rows = [("hunk", None, None, "@@ -3,5 +3,5 @@"),
        (" ", 3, 3, "\tBody"), (" ", 4, 4, "\t{"),
        ("-", 5, None, "\t\tname = JNSQKerbin"), ("+", None, 5, "\t\tname = Kerbin"),
        (" ", 6, 6, "\t\tcacheFile = JNSQ-Reborn/_Cache/JNSQKerbin.bin"),
        (" ", 7, 7, "\t\tJNSQRebornTag = True")]
exp = lambda t: t.replace("\t", TAB)
img = Image.new("RGB", (W, H), PANEL); d = ImageDraw.Draw(img)
head = 52 * S; rh = (H - head) / len(rows)
# largest font whose longest code line fits: gutter = 1.2 + 3 + 3 + 2 chars
longest = max(len(exp(r[3])) for r in rows) + 9.2
sz = 30
while sz > 10 and ImageDraw.Draw(img).textlength("0", font=F(sz)) * longest > W - 24 * S:
    sz -= 0.5
mono = F(sz); cw = d.textlength("0", font=mono)
g1 = cw * 1.2; g2 = g1 + cw * 3; gm = g2 + cw * 3; code = gm + cw * 2
d.rectangle((0, 0, W, head), fill=(16, 20, 26))
d.line((0, head, W, head), fill=BORDER, width=S)
d.text((g1, head / 2), "GameData/JNSQ-Reborn/Bodies/Kerbin.cfg", font=F(sz * 0.9), fill=TXT, anchor="lm")
for i, (k, a, b, t) in enumerate(rows):
    y0 = head + i * rh; y1 = y0 + rh; ym = (y0 + y1) / 2
    if k == "hunk":
        d.rectangle((0, y0, W, y1), fill=HUNK); d.text((g1, ym), t, font=mono, fill=HUNKT, anchor="lm"); continue
    if k in "-+":
        d.rectangle((0, y0, W, y1), fill=DEL if k == "-" else ADD)
        d.text((gm, ym), k, font=mono, fill=TXT, anchor="lm")
    for n, x in ((a, g1), (b, g2)):
        if n: d.text((x, ym), f"{n:>2}", font=mono, fill=MUT, anchor="lm")
    s = exp(t)
    if k == "-":
        j = s.index("JNSQKerbin"); x0 = code + d.textlength(s[:j], font=mono)
        x1 = x0 + d.textlength("JNSQ", font=mono)
        d.rounded_rectangle((x0 - S, y0 + rh * 0.18, x1 + S, y1 - rh * 0.18), radius=3 * S, fill=DELW)
    d.text((code, ym), s, font=mono, fill=TXT, anchor="lm")
img.resize((800, 400), Image.LANCZOS).save(out)
print("font", sz)
