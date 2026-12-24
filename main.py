"""A cat secretly running a Christmas bakery: 1024x1024 wordless picture.

Drawn procedurally with PIL at 2x supersampling, then downscaled.
The cat fills roughly 70% of the frame width; the secret reads through
the moonlit door crack, the sideways glance, flour paw prints, a glowing
oven and a counter of midnight croissants. No text or labels anywhere.
"""

import math
import os
import random
import stat
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 2
W = H = 1024 * S
INK = (46, 34, 44)


def sc(box):
    return tuple(v * S for v in box)


def gradient(top, bottom):
    img = Image.new("RGB", (W, H), top)
    px = img.load()
    for y in range(H):
        t = y / H
        row = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(0, W, 8):
            for dx in range(8):
                px[x + dx, y] = row
    return img


def ellipse(d, box, fill, outline=None, width=1):
    d.ellipse(sc(box), fill=fill, outline=outline, width=width * S)


def poly(d, pts, fill, outline=None, width=1):
    d.polygon([(x * S, y * S) for x, y in pts], fill=fill,
              outline=outline, width=width * S)


def line(d, pts, fill, width=4):
    d.line([(x * S, y * S) for x, y in pts], fill=fill,
           width=width * S, joint="curve")


def rrect(d, box, radius, fill, outline=None, width=1):
    d.rounded_rectangle(sc(box), radius=radius * S, fill=fill,
                        outline=outline, width=width * S)


def croissant(d, cx, cy, r):
    for dx, rr in [(-r, r * 0.55), (-r * 0.45, r * 0.8), (0, r),
                   (r * 0.45, r * 0.8), (r, r * 0.55)]:
        ellipse(d, (cx + dx - rr, cy - rr * 0.72, cx + dx + rr,
                    cy + rr * 0.72), (222, 158, 84), (150, 96, 44), 3)
    line(d, [(cx - r * 0.4, cy - r * 0.5), (cx - r * 0.4, cy + r * 0.5)],
         (170, 110, 52), width=4)
    line(d, [(cx + r * 0.4, cy - r * 0.5), (cx + r * 0.4, cy + r * 0.5)],
         (170, 110, 52), width=4)


def paw_print(d, cx, cy, r, color):
    ellipse(d, (cx - r, cy - r * 0.7, cx + r, cy + r * 0.9), color)
    for dx, dy in [(-r * 1.1, -r * 0.9), (-r * 0.38, -r * 1.25),
                   (r * 0.38, -r * 1.25), (r * 1.1, -r * 0.9)]:
        ellipse(d, (cx + dx - r * 0.42, cy + dy - r * 0.42,
                    cx + dx + r * 0.42, cy + dy + r * 0.42), color)


def draw():
    img = gradient((24, 44, 66), (62, 44, 58))
    d = ImageDraw.Draw(img, "RGBA")
    rng = random.Random(21)
    # moonlit door crack on the left: somebody might come in
    poly(d, [(0, 120), (86, 170), (86, 900), (0, 960)], (190, 220, 255, 200))
    poly(d, [(86, 170), (150, 140), (150, 930), (86, 900)], (84, 58, 44), INK, 4)
    ellipse(d, (112, 520, 140, 548), (255, 214, 120), INK, 3)
    for _ in range(60):  # stars / flour motes in the dark
        x, y = rng.uniform(0, 1024), rng.uniform(0, 620)
        ellipse(d, (x - 3, y - 3, x + 3, y + 3), (255, 255, 255, 120))
    # garland with baubles across the top
    pts = [(x, 66 + 44 * math.sin(x / 150)) for x in range(0, 1025, 24)]
    line(d, pts, (36, 110, 66), width=13)
    for i, x in enumerate(range(60, 1024, 92)):
        y = 66 + 44 * math.sin(x / 150) + 26
        col = [(214, 52, 60), (255, 196, 64), (240, 240, 245)][i % 3]
        ellipse(d, (x - 17, y - 17, x + 17, y + 17), col, INK, 3)
        ellipse(d, (x - 7, y - 9, x + 1, y - 1), (255, 255, 255, 190))
    # glowing oven on the right
    rrect(d, (800, 330, 1010, 790), 26, (96, 62, 54), INK, 5)
    rrect(d, (828, 420, 982, 660), 90, (255, 150, 52), INK, 5)
    rrect(d, (848, 448, 962, 632), 70, (255, 196, 92))
    for cx in (884, 928):
        croissant(d, cx, 566, 30)
    for x in (850, 905, 960):
        ellipse(d, (x - 13, 356, x + 13, 382), (214, 52, 60), INK, 3)
    line(d, [(828, 700), (982, 700)], INK, width=8)

    # ---- cat body + apron (spans x 150..850) ----
    ellipse(d, (170, 560, 850, 1030), (238, 150, 70))
    poly(d, [(300, 620), (720, 620), (790, 1024), (230, 1024)],
         (178, 44, 52), INK, 5)                                # red apron
    poly(d, [(420, 620), (600, 620), (510, 740)], (255, 246, 230), INK, 4)
    # tail curling up on the left with stripes
    pts = [(220, 880), (130, 760), (140, 600), (210, 500)]
    line(d, pts, (238, 150, 70), width=64)
    for x, y in [(150, 700), (152, 610), (186, 530)]:
        line(d, [(x - 26, y), (x + 26, y - 12)], (190, 104, 44), width=12)

    # ---- head ----
    poly(d, [(250, 330), (286, 110), (452, 250)], (238, 150, 70), INK, 6)
    poly(d, [(770, 330), (734, 110), (568, 250)], (238, 150, 70), INK, 6)
    poly(d, [(296, 292), (316, 168), (408, 248)], (255, 190, 190))
    poly(d, [(724, 292), (704, 168), (612, 248)], (255, 190, 190))
    ellipse(d, (190, 190, 830, 720), (246, 164, 82), INK, 6)
    # tabby stripes
    for x in (400, 510, 620):
        line(d, [(x, 214), (x - 8, 292)], (190, 104, 44), width=15)
    for x, y in [(226, 430), (232, 500), (794, 430), (788, 500)]:
        line(d, [(x - 30, y), (x + 30, y + 8)], (190, 104, 44), width=12)
    ellipse(d, (330, 470, 690, 700), (255, 240, 218))          # muzzle
    # chef hat, slightly askew
    for cx, cy, r in [(380, 176, 92), (510, 140, 108), (640, 176, 92)]:
        ellipse(d, (cx - r, cy - r, cx + r, cy + r), (252, 250, 246), INK, 5)
    rrect(d, (300, 196, 720, 286), 26, (240, 238, 232), INK, 5)
    ellipse(d, (648, 120, 700, 168), (255, 246, 230), INK, 3)  # flour blob
    # sideways guilty glance toward the door
    for cx in (398, 612):
        ellipse(d, (cx - 56, 376, cx + 56, 478), (255, 255, 255), INK, 4)
        ellipse(d, (cx - 44, 398, cx + 2, 462), (52, 120, 72))
        ellipse(d, (cx - 30, 406, cx - 14, 454), (30, 24, 28))
        ellipse(d, (cx - 38, 404, cx - 24, 420), (255, 255, 255))
    line(d, [(330, 356), (452, 340)], INK, width=11)           # raised brows
    line(d, [(566, 340), (688, 356)], INK, width=11)
    poly(d, [(486, 528), (534, 528), (510, 556)], (232, 110, 130), INK, 3)
    d.arc(sc((446, 540, 510, 606)), 20, 160, fill=INK, width=6 * S)
    d.arc(sc((510, 540, 574, 606)), 20, 160, fill=INK, width=6 * S)
    ellipse(d, (496, 606, 524, 634), (255, 170, 180), INK, 3)  # tongue tip
    for side in (-1, 1):                                       # whiskers
        for dy in (-22, 0, 22):
            line(d, [(510 + side * 92, 552 + dy),
                     (510 + side * 268, 540 + dy * 2)], (255, 255, 255), width=4)
    ellipse(d, (256, 512, 356, 572), (255, 170, 150, 140))
    ellipse(d, (664, 512, 764, 572), (255, 170, 150, 140))
    # holly on the apron strap
    ellipse(d, (688, 640, 744, 676), (36, 110, 66), INK, 3)
    ellipse(d, (700, 664, 728, 692), (214, 52, 60), INK, 3)

    # ---- counter, dough, rolling pin, tray ----
    rrect(d, (-20, 838, 1044, 1044), 16, (110, 70, 48), INK, 4)
    rrect(d, (-20, 838, 1044, 878), 12, (146, 96, 62))
    ellipse(d, (250, 806, 700, 940), (250, 232, 196), INK, 4)  # dough sheet
    for _ in range(70):                                        # flour dust
        x, y = rng.uniform(180, 800), rng.uniform(790, 950)
        ellipse(d, (x - 4, y - 3, x + 4, y + 3), (255, 252, 244, 200))
    # paws on the rolling pin
    line(d, [(330, 700), (372, 806)], (246, 164, 82), width=76)
    line(d, [(690, 700), (648, 806)], (246, 164, 82), width=76)
    rrect(d, (300, 786, 720, 850), 30, (196, 140, 88), INK, 5)  # pin barrel
    rrect(d, (238, 800, 308, 836), 16, (150, 96, 54), INK, 4)
    rrect(d, (712, 800, 782, 836), 16, (150, 96, 54), INK, 4)
    for cx in (372, 648):
        ellipse(d, (cx - 56, 756, cx + 56, 838), (255, 240, 218), INK, 5)
        for dx in (-28, 0, 28):
            line(d, [(cx + dx, 830), (cx + dx, 802)], INK, width=5)
    # tray of croissants right, gingerbread left
    rrect(d, (716, 884, 1004, 922), 12, (170, 182, 192), INK, 4)
    croissant(d, 786, 872, 44)
    croissant(d, 884, 862, 50)
    croissant(d, 962, 876, 40)
    ellipse(d, (96, 862, 196, 962), (168, 104, 56), INK, 4)
    for x, y in [(128, 898), (164, 898), (146, 930)]:
        ellipse(d, (x - 8, y - 8, x + 8, y + 8), (255, 246, 230))
    d.arc(sc((122, 896, 170, 940)), 20, 160, fill=(255, 246, 230), width=5 * S)
    # flour paw prints sneaking across the counter
    paw_print(d, 250, 972, 17, (255, 252, 244, 220))
    paw_print(d, 330, 1002, 15, (255, 252, 244, 180))
    paw_print(d, 640, 986, 16, (255, 252, 244, 200))
    # crescent moon in the door crack + a mouse accomplice peeking in
    ellipse(d, (8, 196, 76, 264), (255, 240, 190))
    ellipse(d, (34, 188, 96, 256), (24, 44, 66))
    ellipse(d, (118, 952, 196, 1010), (168, 172, 184), INK, 3)
    ellipse(d, (128, 928, 162, 962), (168, 172, 184), INK, 3)
    ellipse(d, (136, 936, 154, 954), (255, 190, 190))
    ellipse(d, (176, 972, 190, 986), (30, 24, 28))
    line(d, [(118, 992), (64, 1006)], (232, 170, 180), width=7)
    img = img.filter(ImageFilter.GaussianBlur(0.6 * S))
    return img.resize((1024, 1024), Image.LANCZOS)


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "entry.png"
    draw().save(path, "PNG", optimize=True)
    try:
        path.chmod(stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    except PermissionError:
        pass
    print(path, path.stat().st_size)


if __name__ == "__main__":
    main()
