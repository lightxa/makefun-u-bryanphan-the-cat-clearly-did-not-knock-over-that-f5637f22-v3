#!/usr/bin/env python3
"""Original square illustration: an innocent cat beside a spilled coffee mug."""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

S = 3
W = H = 1024
img = Image.new("RGB", (W * S, H * S), (247, 227, 195))
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(points):
    return [(sc(x), sc(y)) for x, y in points]


def ellipse(b, **kw):
    d.ellipse(box(*b), **kw)


def rrect(b, r, **kw):
    d.rounded_rectangle(box(*b), radius=sc(r), **kw)


def poly(points, **kw):
    d.polygon(pts(points), **kw)


def line(points, fill, width=4):
    d.line(pts(points), fill=fill, width=max(1, int(sc(width))), joint="curve")


def arc(b, start, end, fill, width=4):
    d.arc(box(*b), start=start, end=end, fill=fill, width=max(1, int(sc(width))))


def bez(p0, p1, p2, p3, n=48):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        out.append((x, y))
    return out


def blob(points, fill):
    """Smooth closed blob through points using quadratic midpoints."""
    smooth = []
    n = len(points)
    for i in range(n):
        p0 = points[i]
        p1 = points[(i + 1) % n]
        mid = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
        prev = points[i - 1]
        pmid = ((prev[0] + p0[0]) / 2, (prev[1] + p0[1]) / 2)
        for j in range(14):
            t = j / 14
            u = 1 - t
            smooth.append((u * u * pmid[0] + 2 * u * t * p0[0] + t * t * mid[0],
                           u * u * pmid[1] + 2 * u * t * p0[1] + t * t * mid[1]))
    poly(smooth, fill=fill)


# ---- room: warm wall, arched window glow, wooden table ----
for y in range(H):
    t = y / H
    c = (int(250 - 18 * t), int(231 - 34 * t), int(198 - 48 * t))
    d.line([(0, sc(y)), (sc(W), sc(y))], fill=c, width=S)

# big sage arch behind the cat (halo staging)
rrect((92, 62, 700, 760), 300, fill=(126, 178, 160))
rrect((122, 92, 670, 760), 272, fill=(154, 199, 180))
ellipse((470, 120, 625, 275), fill=(255, 214, 130, 200))  # sun disc
for x in (210, 330, 450):
    line([(x, 150), (x - 40, 700)], (255, 255, 255, 42), 26)  # window light

# crooked picture frame, top right (something else got knocked too)
frame = [(768, 96), (950, 126), (932, 292), (750, 262)]
poly(frame, fill=(120, 72, 44))
poly([(786, 122), (930, 146), (916, 266), (772, 242)], fill=(250, 240, 216))
# little fish in the frame
ellipse((806, 176, 884, 222), fill=(232, 126, 84))
poly([(878, 199), (912, 176), (910, 224)], fill=(232, 126, 84))
ellipse((820, 190, 832, 202), fill=(60, 40, 30))

# hanging plant, top left
line([(96, 0), (96, 74)], (110, 80, 55), 4)
poly([(58, 74), (134, 74), (120, 132), (72, 132)], fill=(196, 96, 70))
for ang, ln in ((-50, 74), (-25, 92), (0, 100), (25, 92), (50, 74)):
    ex = 96 + ln * math.sin(math.radians(ang))
    ey = 78 - ln * math.cos(math.radians(ang)) * 0.55
    line(bez((96, 80), (96 + ang * 0.5, 40), (ex, ey + 26), (ex, ey)), (74, 138, 92), 9)
    ellipse((ex - 13, ey - 9, ex + 13, ey + 9), fill=(92, 160, 106))

# table
poly([(0, 716), (1024, 680), (1024, 1024), (0, 1024)], fill=(156, 94, 56))
poly([(0, 716), (1024, 680), (1024, 724), (0, 762)], fill=(178, 112, 68))
for i, y in enumerate((800, 866, 936)):
    line([(0, y + 14), (1024, y - 22)], (128, 74, 42, 160), 5)
for x in (150, 430, 720):
    line([(x, 742), (x - 60, 1024)], (128, 74, 42, 90), 4)

# soft shadows
shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
sd.ellipse(box(150, 806, 640, 892), fill=(70, 36, 18, 120))
sd.ellipse(box(596, 812, 968, 884), fill=(70, 36, 18, 110))
img.paste(Image.alpha_composite(img.convert("RGBA"), shadow.filter(ImageFilter.GaussianBlur(14 * S))).convert("RGB"), (0, 0))
d = ImageDraw.Draw(img, "RGBA")

# ---- coffee spill (drawn before mug so mug sits in it) ----
blob([(600, 872), (664, 838), (760, 820), (872, 832), (944, 866),
      (920, 902), (962, 922), (872, 944), (726, 950), (622, 934),
      (560, 908), (606, 892)], fill=(92, 52, 30))
blob([(640, 876), (728, 846), (846, 852), (908, 884), (848, 918),
      (706, 922), (632, 902)], fill=(122, 74, 42))
line(bez((676, 884), (740, 868), (806, 870), (862, 888)), (255, 230, 198, 165), 8)
line(bez((712, 908), (776, 898), (830, 902), (872, 914)), (255, 230, 198, 105), 5)
for cx, cy, r in ((584, 884, 13), (566, 850, 8), (952, 846, 10), (972, 896, 7), (640, 952, 9)):
    ellipse((cx - r, cy - r * 0.62, cx + r, cy + r * 0.62), fill=(104, 60, 34))

# incriminating paw prints trailing from the spill toward the cat
def paw_print(cx, cy, ang, scale=1.0, alpha=190):
    ellipse((cx - 15 * scale, cy - 11 * scale, cx + 15 * scale, cy + 11 * scale),
            fill=(86, 48, 28, alpha))
    for da in (-42, -14, 14, 42):
        a = math.radians(ang + da)
        tx, ty = cx + 24 * scale * math.cos(a), cy + 20 * scale * math.sin(a)
        ellipse((tx - 7 * scale, ty - 6 * scale, tx + 7 * scale, ty + 6 * scale),
                fill=(86, 48, 28, alpha))

# (prints are stamped in the foreground, after the tail, below)

# ---- cat body ----
ORANGE = (238, 146, 62)
DARK = (196, 102, 40)
CREAM = (255, 238, 210)
INK = (74, 44, 30)

# tail curling around the front, tip pointing at the spill
tail = bez((196, 800), (250, 900), (520, 916), (636, 862))
line(tail, ORANGE, 54)
line(tail, (244, 160, 78), 38)
for t in (0.18, 0.38, 0.58, 0.78):
    i = int(t * (len(tail) - 1))
    x, y = tail[i]
    line([(x - 6, y - 20), (x + 8, y + 20)], DARK, 11)
ellipse((606, 832, 668, 884), fill=CREAM)  # tail tip

# foreground coffee paw prints: the trail leads straight to the suspect
paw_print(566, 944, 195, 1.15, 215)
paw_print(478, 972, 180, 1.05, 185)
paw_print(392, 946, 200, 0.95, 150)

# haunches and pear-shaped body
ellipse((168, 620, 330, 856), fill=ORANGE)
ellipse((472, 620, 634, 856), fill=ORANGE)
blob([(400, 470), (548, 540), (586, 700), (540, 838), (400, 862),
      (262, 838), (216, 700), (252, 540)], fill=ORANGE)
blob([(400, 560), (486, 620), (500, 748), (452, 842), (400, 852),
      (348, 842), (302, 748), (316, 620)], fill=CREAM)
# body stripes
for sx, sy in ((258, 600), (250, 664), (544, 600), (552, 664)):
    arc((sx - 34, sy - 16, sx + 34, sy + 30), 300, 80, DARK, 10)

# planted front leg
rrect((306, 646, 366, 842), 28, fill=ORANGE)
line([(312, 668), (312, 824)], DARK, 6)
line([(360, 668), (360, 824)], DARK, 6)
ellipse((292, 814, 382, 862), fill=CREAM)
arc((292, 814, 382, 862), 0, 180, (214, 164, 128), 5)
for tx in (322, 344):
    line([(tx, 832), (tx, 850)], (214, 164, 128), 4)

# raised right paw, held up mid-air toward the mug, coffee on the pads
line(bez((492, 640), (566, 612), (606, 584), (624, 540)), ORANGE, 52)
ellipse((586, 492, 664, 572), fill=CREAM)
ellipse((606, 522, 646, 556), fill=(240, 150, 150))  # main pad
for px, py in ((600, 506), (624, 496), (646, 508)):
    ellipse((px - 10, py - 12, px + 10, py + 12), fill=(240, 150, 150))
ellipse((612, 530, 640, 552), fill=(92, 52, 30, 215))  # coffee smear on pad
line([(626, 560), (626, 592)], (92, 52, 30), 7)         # drip
ellipse((618, 590, 634, 610), fill=(92, 52, 30))

# ---- head ----
# ears
for sgn in (-1, 1):
    bx = 400 + sgn * 128
    poly([(bx - sgn * 66, 300), (bx + sgn * 26, 148), (bx + sgn * 96, 282)], fill=ORANGE)
    poly([(bx - sgn * 34, 282), (bx + sgn * 24, 186), (bx + sgn * 66, 272)], fill=(248, 178, 168))
ellipse((212, 216, 588, 566), fill=ORANGE)
ellipse((252, 420, 548, 566), fill=(246, 164, 84))  # cheek warmth
ellipse((318, 452, 482, 560), fill=CREAM)          # muzzle
# forehead stripes
for dx, ln in ((-58, 44), (0, 56), (58, 44)):
    line([(400 + dx, 232), (400 + dx, 232 + ln)], DARK, 13)
for sgn in (-1, 1):
    line([(400 + sgn * 150, 380), (400 + sgn * 184, 396)], DARK, 10)
    line([(400 + sgn * 146, 432), (400 + sgn * 178, 440)], DARK, 10)

# huge innocent eyes, pupils slid away from the mug (to the left and up)
for cx in (322, 478):
    ellipse((cx - 52, 330, cx + 52, 452), fill=(255, 252, 246))
    ellipse((cx - 52, 330, cx + 52, 452), outline=INK, width=int(sc(5)))
    ellipse((cx - 44, 340, cx + 8, 410), fill=(86, 156, 110))       # iris, offset left/up
    ellipse((cx - 32, 350, cx - 6, 400), fill=(38, 30, 28))         # pupil
    ellipse((cx - 30, 348, cx - 14, 366), fill=(255, 255, 255))
    ellipse((cx - 12, 382, cx - 2, 392), fill=(255, 255, 255, 220))
    arc((cx - 56, 318, cx + 56, 440), 180, 360, INK, 8)             # upper lid
# raised brows: the picture of innocence
arc((262, 286, 382, 356), 195, 335, INK, 9)
arc((418, 286, 538, 356), 205, 345, INK, 9)

# nose, tiny mouth, blush, whiskers
poly([(382, 470), (418, 470), (400, 492)], fill=(238, 120, 128))
arc((362, 478, 402, 516), 20, 160, INK, 6)
arc((398, 478, 438, 516), 20, 160, INK, 6)
ellipse((252, 452, 316, 490), fill=(248, 150, 130, 110))
ellipse((484, 452, 548, 490), fill=(248, 150, 130, 110))
for sgn in (-1, 1):
    for dy, tilt in ((-16, -26), (2, -4), (20, 20)):
        line([(400 + sgn * 66, 482 + dy), (400 + sgn * 196, 482 + dy + tilt)],
             (255, 250, 240, 225), 5)

# ---- tipped mug, mouth toward the spill ----
# handle up in the air
arc((806, 596, 934, 730), 300, 130, (204, 74, 66), 30)
arc((806, 596, 934, 730), 300, 130, (226, 96, 84), 18)
# body lying on its side, slight tilt
blob([(668, 700), (760, 664), (872, 676), (912, 728), (896, 806),
      (796, 838), (696, 824), (656, 764)], fill=(226, 96, 84))
blob([(668, 700), (760, 664), (872, 676), (900, 706), (760, 724),
      (676, 738)], fill=(240, 122, 104))
# cream band + heart
line(bez((742, 676), (728, 730), (730, 790), (748, 830)), CREAM, 22)
ellipse((796, 726, 828, 756), fill=CREAM)
ellipse((822, 726, 854, 756), fill=CREAM)
poly([(798, 744), (852, 744), (825, 786)], fill=CREAM)
# open mouth of the mug with coffee still inside
ellipse((622, 682, 712, 828), fill=(255, 244, 224))
ellipse((636, 696, 700, 814), fill=(92, 52, 30))
ellipse((646, 712, 684, 780), fill=(116, 68, 38))
arc((640, 700, 698, 812), 120, 300, (255, 226, 190, 170), 6)
# coffee stream pouring from mouth into the puddle
line(bez((656, 806), (648, 844), (656, 862), (676, 876)), (92, 52, 30), 16)
line(bez((656, 806), (648, 844), (656, 862), (676, 876)), (130, 82, 46), 7)
for cx, cy, r in ((716, 656, 9), (748, 632, 6), (690, 640, 5)):
    ellipse((cx - r, cy - r, cx + r, cy + r), fill=(104, 60, 34))  # splash droplets

# steam curls: it was freshly poured, moments ago
for x0, hgt in ((700, 120), (790, 150), (866, 110)):
    line(bez((x0, 646), (x0 - 26, 646 - hgt * 0.4), (x0 + 26, 646 - hgt * 0.7), (x0, 646 - hgt)),
         (255, 252, 246, 150), 10)

# gentle grain + vignette
rng = random.Random(7)
for _ in range(2600):
    x, y = rng.uniform(0, W), rng.uniform(0, H)
    r = rng.uniform(0.7, 1.8)
    tone = (255, 255, 255, 16) if rng.random() < 0.5 else (90, 55, 30, 14)
    ellipse((x - r, y - r, x + r, y + r), fill=tone)

out = img.resize((W, H), Image.LANCZOS)
path = Path(__file__).resolve().parent / "output" / "entry.png"
path.parent.mkdir(parents=True, exist_ok=True)
out.save(path, optimize=True)
print(path, out.size, path.stat().st_size)
