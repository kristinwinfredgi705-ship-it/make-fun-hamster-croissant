#!/usr/bin/env python3
"""Hamster vs. Croissant: The Wordless Rescue.

Draws one wordless comedy picture with nothing but the Python
standard library: a tiny determined hamster, dotted red bandana
tied on, hauling a giant bakery croissant across a cozy kitchen
counter toward its little house, rope in both paws, feet braced
and sliding, sweat flying, crumbs trailing from the empty plate
behind, a baby hamster waving from the glowing doorway.

The scene is rasterised at twice the final size with simple span
fills (ellipses, polygons, capsules) and box-downsampled to
1024x1024 for clean edges, then written as a PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
No text, no speech, no sound-effect lettering anywhere.
"""

import math
import os
import struct
import zlib

SIZE = 1024
SS = 2                      # supersample factor
W = SIZE * SS
buf = bytearray(W * W * 3)


def _span(y, x0, x1, rgb, alpha):
    """Fill one horizontal span on supersampled row y."""
    if y < 0 or y >= W:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    r, g, b = rgb
    base = y * W * 3
    if alpha >= 1.0:
        row = bytes((r, g, b)) * (x1 - x0 + 1)
        buf[base + x0 * 3: base + (x1 + 1) * 3] = row
    else:
        keep = 1.0 - alpha
        for x in range(x0, x1 + 1):
            i = base + x * 3
            buf[i] = int(buf[i] * keep + r * alpha)
            buf[i + 1] = int(buf[i + 1] * keep + g * alpha)
            buf[i + 2] = int(buf[i + 2] * keep + b * alpha)


def rect(x0, y0, x1, y1, rgb, alpha=1.0):
    for y in range(int(y0 * SS), int(y1 * SS) + 1):
        _span(y, x0 * SS, x1 * SS, rgb, alpha)


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0, rot=0.0):
    """Filled ellipse, optionally rotated (rot in radians)."""
    cx, cy, rx, ry = cx * SS, cy * SS, rx * SS, ry * SS
    c, s = math.cos(rot), math.sin(rot)
    reach = math.sqrt((rx * c) ** 2 + (ry * s) ** 2)
    yreach = math.sqrt((rx * s) ** 2 + (ry * c) ** 2)
    for y in range(int(cy - yreach), int(cy + yreach) + 1):
        dy = y - cy
        # ((u c + dy s)/rx)^2 + ((-u s + dy c)/ry)^2 = 1, u = x - cx
        A = (c / rx) ** 2 + (s / ry) ** 2
        B = 2 * dy * c * s * (1 / rx ** 2 - 1 / ry ** 2)
        C = (dy * s / rx) ** 2 + (dy * c / ry) ** 2 - 1
        disc = B * B - 4 * A * C
        if disc < 0:
            continue
        root = math.sqrt(disc)
        _span(y, cx + (-B - root) / (2 * A), cx + (-B + root) / (2 * A),
              rgb, alpha)


def circle(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def polygon(points, rgb, alpha=1.0):
    pts = [(x * SS, y * SS) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _span(y, nodes[i], nodes[i + 1], rgb, alpha)


def capsule(x0, y0, x1, y1, r, rgb, alpha=1.0):
    """Thick line with round ends."""
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist / max(1.0, r * 0.5)))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, rgb, alpha)


def polyline(points, r, rgb, alpha=1.0):
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        capsule(x0, y0, x1, y1, r, rgb, alpha)


def arc(cx, cy, rx, ry, a0, a1, r, rgb, alpha=1.0):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 4))
    pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
            cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
           for i in range(steps + 1)]
    polyline(pts, r, rgb, alpha)


def rounded_rect(x0, y0, x1, y1, rad, rgb, alpha=1.0):
    rect(x0 + rad, y0, x1 - rad, y1, rgb, alpha)
    rect(x0, y0 + rad, x1, y1 - rad, rgb, alpha)
    for cx, cy in ((x0 + rad, y0 + rad), (x1 - rad, y0 + rad),
                   (x0 + rad, y1 - rad), (x1 - rad, y1 - rad)):
        circle(cx, cy, rad, rgb, alpha)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- palette
WALL_TOP = (250, 236, 210)
WALL_BOT = (243, 214, 172)
TILE_LINE = (222, 190, 150)
WOOD_TOP = (196, 138, 84)
WOOD_BOT = (158, 102, 58)
WOOD_LINE = (138, 88, 50)
CREAM = (255, 243, 222)
WHITE = (255, 252, 246)
SHADOW = (90, 55, 30)
CRUST_DARK = (138, 77, 28)
CRUST = (217, 138, 61)
CRUST_LIGHT = (240, 178, 94)
CRUST_PALE = (250, 205, 140)
FUR = (242, 166, 90)
FUR_DARK = (214, 128, 62)
PINK = (244, 160, 150)
INK = (74, 44, 28)
RED = (206, 62, 54)
RED_DARK = (170, 44, 40)
ROPE = (176, 140, 96)
ROPE_DARK = (140, 108, 70)
SKY = (196, 226, 238)
SUN = (255, 214, 110)
LEAF = (116, 168, 104)
BLUE = (110, 150, 190)


def background():
    # warm kitchen wall, gentle vertical gradient
    for y in range(0, 700):
        rect(0, y, SIZE, y + 1, lerp(WALL_TOP, WALL_BOT, y / 700))
    # subtle backsplash tiles
    for y in range(96, 700, 92):
        rect(0, y, SIZE, y + 3, TILE_LINE, 0.45)
    for row, y in enumerate(range(96, 700, 92)):
        offset = 70 if row % 2 else 0
        for x in range(offset, SIZE, 140):
            rect(x, y, x + 3, min(y + 92, 700), TILE_LINE, 0.35)
    # window with morning light, upper left
    rounded_rect(78, 64, 428, 404, 26, (255, 250, 238))
    rounded_rect(96, 82, 410, 386, 18, SKY)
    circle(340, 150, 62, (255, 232, 168), 0.55)
    circle(340, 150, 44, SUN)
    ellipse(180, 150, 62, 24, WHITE, 0.9)
    ellipse(226, 138, 44, 20, WHITE, 0.9)
    ellipse(150, 300, 70, 22, WHITE, 0.75)
    rect(246, 82, 260, 386, (255, 250, 238))
    rect(96, 226, 410, 240, (255, 250, 238))
    rect(64, 400, 442, 418, (255, 250, 238))
    # little plant on the sill
    polygon([(150, 362), (196, 362), (188, 402), (158, 402)], (196, 104, 72))
    for dx, dy, r in ((-26, -34, 24), (0, -48, 28), (28, -32, 22),
                      (-12, -58, 20), (16, -60, 18)):
        circle(173 + dx, 362 + dy, r, LEAF)
    # shelf with jars, upper right, kept quiet
    rect(668, 196, 972, 212, (170, 116, 70))
    rect(668, 212, 972, 218, (146, 96, 56))
    for x, w, h, body, lid in ((700, 62, 96, (238, 222, 196), RED),
                               (786, 52, 76, (226, 208, 182), BLUE),
                               (862, 70, 108, (242, 228, 202), (116, 168, 104))):
        rounded_rect(x, 196 - h, x + w, 196, 10, body)
        rect(x - 3, 196 - h - 14, x + w + 3, 196 - h + 2, lid)
        ellipse(x + w / 2, 196 - h / 2, w * 0.3, h * 0.3, WHITE, 0.35)
    # wooden counter
    for y in range(692, SIZE):
        rect(0, y, SIZE, y + 1, lerp(WOOD_TOP, WOOD_BOT, (y - 692) / 332))
    rect(0, 692, SIZE, 706, (214, 158, 102))
    rect(0, 706, SIZE, 712, WOOD_LINE, 0.6)
    for y in (812, 918):
        rect(0, y, SIZE, y + 4, WOOD_LINE, 0.4)
    # a few grain strokes
    for x0, y0, x1 in ((60, 770, 300), (520, 856, 820), (120, 958, 430),
                       (640, 962, 940), (380, 762, 560)):
        capsule(x0, y0, x1, y0 + 6, 3, WOOD_LINE, 0.3)


def soft_shadow(cx, cy, rx, ry):
    ellipse(cx, cy, rx, ry, SHADOW, 0.22)
    ellipse(cx, cy, rx * 0.72, ry * 0.72, SHADOW, 0.18)


def hamster_house():
    """The destination: a tiny house with a warm open door, far left."""
    soft_shadow(112, 812, 104, 20)
    # walls and roof
    rounded_rect(38, 648, 186, 806, 14, (238, 214, 178))
    polygon([(22, 662), (112, 578), (202, 662), (182, 662),
             (112, 600), (42, 662)], (196, 104, 72))
    polygon([(22, 662), (112, 578), (202, 662), (188, 662),
             (112, 592), (36, 662)], (214, 122, 84))
    # round window with warm light
    circle(112, 652, 21, (255, 206, 120))
    arc(112, 652, 21, 21, 0, 2 * math.pi, 4, (170, 116, 70))
    capsule(112, 631, 112, 673, 3, (170, 116, 70))
    # arched doorway, glowing, door swung open toward the rescue
    rounded_rect(84, 706, 140, 806, 26, (120, 74, 44))
    rounded_rect(90, 712, 134, 806, 22, (255, 196, 104))
    # a baby hamster peeks from the doorway, waving the rescuer home
    capsule(96, 770, 72, 740, 8, FUR_DARK)            # waving arm
    circle(70, 736, 10, CREAM)                        # waving paw
    ellipse(112, 792, 24, 20, CREAM)                  # little body
    circle(94, 738, 11, FUR_DARK)                     # ears
    circle(130, 738, 11, FUR_DARK)
    circle(94, 738, 5, PINK)
    circle(130, 738, 5, PINK)
    circle(112, 758, 27, FUR)                         # head
    ellipse(112, 772, 17, 12, CREAM)                  # muzzle
    circle(102, 754, 4.5, INK)                        # hopeful eyes
    circle(122, 754, 4.5, INK)
    circle(103.5, 752.5, 1.6, WHITE)
    circle(123.5, 752.5, 1.6, WHITE)
    ellipse(112, 766, 4.5, 3.5, (226, 120, 116))       # nose
    arc(112, 768, 8, 6, 0.15 * math.pi, 0.85 * math.pi, 2.5, INK)
    ellipse(92, 766, 8, 5.5, PINK, 0.8)               # blush
    ellipse(132, 766, 8, 5.5, PINK, 0.8)
    polygon([(140, 716), (178, 736), (178, 806), (140, 806)], (170, 116, 70))
    polygon([(146, 726), (172, 740), (172, 796), (146, 796)], (190, 134, 84))
    circle(166, 768, 5, (120, 74, 44))
    # welcome mat of crumbs
    ellipse(112, 812, 58, 12, (206, 160, 104))


def plate_and_crumbs():
    """The empty plate the croissant escaped from, crumb trail behind."""
    soft_shadow(806, 792, 196, 26)
    ellipse(806, 778, 198, 44, (214, 226, 238))
    ellipse(806, 772, 198, 44, WHITE)
    ellipse(806, 772, 150, 31, (238, 242, 248))
    arc(806, 772, 172, 37, 0.15 * math.pi, 0.85 * math.pi, 5, BLUE, 0.8)
    # crumbs: on the plate, then a dotted trail toward the croissant
    crumbs = [(742, 766, 9), (806, 758, 7), (864, 770, 10), (700, 782, 8),
              (648, 792, 7), (596, 800, 9), (548, 806, 6), (500, 812, 8),
              (452, 816, 6), (770, 788, 6), (700, 806, 5), (560, 824, 5)]
    for x, y, r in crumbs:
        ellipse(x, y, r, r * 0.62, CRUST_LIGHT)
        ellipse(x - r * 0.3, y - r * 0.25, r * 0.45, r * 0.3, CRUST_PALE)


# croissant segments along a crescent: (cx, cy, rx, ry, rotation)
SEGMENTS = [
    (392, 706, 58, 46, 0.85),
    (452, 646, 86, 72, 0.62),
    (540, 594, 112, 96, 0.34),
    (648, 570, 128, 112, 0.05),
    (756, 594, 112, 96, -0.34),
    (844, 646, 86, 72, -0.62),
    (904, 706, 58, 46, -0.85),
]


def croissant():
    soft_shadow(648, 800, 320, 34)
    # dark outline pass, then golden body, segment by segment
    for cx, cy, rx, ry, rot in SEGMENTS:
        ellipse(cx, cy + 5, rx + 7, ry + 7, CRUST_DARK, rot=rot)
    for cx, cy, rx, ry, rot in SEGMENTS:
        ellipse(cx, cy, rx, ry, CRUST, rot=rot)
        # baked shading low on each segment, highlight high
        ellipse(cx, cy + ry * 0.42, rx * 0.82, ry * 0.5,
                (196, 112, 44), 0.55, rot=rot)
        ellipse(cx - rx * 0.18, cy - ry * 0.34, rx * 0.62, ry * 0.42,
                CRUST_LIGHT, 0.9, rot=rot)
        ellipse(cx - rx * 0.3, cy - ry * 0.48, rx * 0.34, ry * 0.2,
                CRUST_PALE, 0.9, rot=rot)
    # ridge grooves between segments: short soft curves, not sticks
    for (x0, y0, _, _, _), (x1, y1, _, _, _) in zip(SEGMENTS, SEGMENTS[1:]):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ang = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
        bow = 14
        pts = [(mx + t * 30 * math.cos(ang)
                + bow * (1 - (t / 1.15) ** 2) * math.cos(ang - math.pi / 2),
                my + t * 30 * math.sin(ang)
                + bow * (1 - (t / 1.15) ** 2) * math.sin(ang - math.pi / 2))
               for t in (-1.0, -0.5, 0.0, 0.5, 1.0)]
        polyline(pts, 5, CRUST_DARK, 0.38)
        polyline([(x + 7, y + 3) for x, y in pts], 3, CRUST_PALE, 0.45)
    # flaky speckles, fixed spots so every run matches
    flakes = [(470, 618), (560, 550), (620, 510), (700, 528), (790, 578),
              (520, 638), (660, 598), (740, 638), (430, 670), (872, 670),
              (600, 658), (700, 674), (648, 494), (556, 504), (752, 510)]
    for x, y in flakes:
        ellipse(x, y, 13, 6, CRUST_PALE, 0.8, rot=0.4)
    # rope lashed around the near tip, where the hamster hauls
    arc(392, 706, 52, 42, -0.6, 2.4, 8, ROPE)
    arc(392, 706, 52, 42, -0.6, 2.4, 3, ROPE_DARK, 0.7)


def hamster():
    """Tiny, leaning back hard, hauling on the rope."""
    soft_shadow(268, 820, 108, 18)
    # scuff marks where the feet have been sliding
    for x, y, ln in ((300, 826, 52), (268, 838, 66), (330, 812, 40)):
        capsule(x, y, x + ln, y - 4, 4, WOOD_LINE, 0.5)
    # tail nub
    circle(196, 756, 20, CREAM)
    # dust puffs kicked up behind the sliding feet
    for x, y, r in ((356, 818, 16), (384, 828, 12), (338, 834, 11)):
        circle(x, y, r, (232, 200, 160), 0.55)
    # braced legs and feet, dug in toward the croissant, feet apart
    capsule(256, 766, 312, 800, 16, FUR_DARK)
    capsule(226, 778, 252, 810, 16, FUR)
    ellipse(326, 806, 27, 12, PINK)
    ellipse(262, 818, 27, 12, PINK)
    for fx in (316, 334, 252, 270):
        capsule(fx, 799 if fx > 300 else 811,
                fx + 3, 810 if fx > 300 else 822, 2.5, (214, 128, 118))
    # body leaning away from the load
    ellipse(252, 706, 76, 92, FUR, rot=0.42)
    ellipse(232, 726, 50, 66, CREAM, rot=0.42)
    ellipse(214, 660, 34, 48, FUR_DARK, 0.5, rot=0.42)
    # head, cheeks puffed with effort
    circle(222, 596, 66, FUR)
    ellipse(196, 622, 40, 34, CREAM)          # near cheek pouch
    ellipse(252, 628, 34, 28, CREAM)          # far cheek
    ellipse(222, 640, 34, 24, CREAM)          # muzzle
    # ears, flattened back
    ellipse(172, 540, 26, 30, FUR_DARK, rot=-0.5)
    ellipse(174, 544, 14, 17, PINK, rot=-0.5)
    ellipse(258, 534, 24, 28, FUR, rot=0.4)
    ellipse(256, 538, 12, 15, PINK, rot=0.4)
    # red rescue bandana: a tied band, knot tails flying behind
    polygon([(262, 556), (330, 522), (318, 566), (272, 580)], RED)
    polygon([(266, 572), (336, 566), (312, 600), (270, 592)], RED_DARK)
    arc(222, 596, 64, 64, math.pi * 1.12, math.pi * 1.9, 11, RED)
    for a in (1.3, 1.5, 1.7):  # white dots on the band
        circle(222 + 64 * math.cos(math.pi * a),
               596 + 64 * math.sin(math.pi * a), 4, WHITE, 0.9)
    circle(268, 560, 13, RED_DARK)
    # face: one determined eye locked on the load, brow angled down
    capsule(222, 584, 252, 594, 5, INK)
    ellipse(240, 608, 10, 12, INK)
    circle(243, 603, 3.5, WHITE)
    ellipse(224, 632, 9, 7, (226, 120, 116))               # nose
    rounded_rect(210, 646, 240, 664, 7, WHITE)             # gritted teeth
    arc(225, 655, 15, 9, 0, 2 * math.pi, 3, INK, 0.65)
    capsule(225, 647, 225, 663, 3, INK, 0.65)
    capsule(211, 655, 239, 655, 2.5, INK, 0.5)
    # whiskers swept back by the effort, kept short of the house
    for y0, y1 in ((624, 614), (634, 634), (644, 652)):
        capsule(198, y0, 158, y1, 2.5, (150, 110, 84), 0.8)
    # blush of exertion
    ellipse(188, 640, 17, 11, PINK, 0.75)
    # arms stretched to the rope, paws gripping
    capsule(282, 664, 336, 632, 15, FUR)
    capsule(272, 692, 330, 656, 15, FUR_DARK)
    circle(340, 630, 16, CREAM)
    circle(334, 656, 15, CREAM)
    for dx in (-7, 0, 7):
        capsule(340 + dx, 618, 340 + dx, 630, 3, (214, 160, 120))
    # sweat drops flying off
    for x, y, r in ((150, 560, 11), (128, 606, 9), (168, 512, 8),
                    (300, 540, 8)):
        polygon([(x, y - r * 1.7), (x - r * 0.8, y + r * 0.4),
                 (x + r * 0.8, y + r * 0.4)], (140, 196, 232))
        circle(x, y + r * 0.35, r * 0.8, (140, 196, 232))
        circle(x - r * 0.3, y, r * 0.3, WHITE, 0.9)
    # strain lines by the braced feet
    for x0, y0, x1, y1 in ((352, 780, 386, 762), (358, 806, 394, 800),
                            (346, 752, 374, 728)):
        capsule(x0, y0, x1, y1, 5, (170, 116, 70), 0.8)


def rope():
    """From the hamster's paws to the lashed croissant tip, taut."""
    polyline([(340, 630), (368, 664), (396, 696)], 9, ROPE_DARK)
    polyline([(340, 630), (368, 664), (396, 696)], 6, ROPE)
    polyline([(334, 656), (366, 686), (394, 714)], 9, ROPE_DARK)
    polyline([(334, 656), (366, 686), (394, 714)], 6, ROPE)
    for x in (352, 370, 386):
        capsule(x, 640 + (x - 352), x + 6, 658 + (x - 352), 3, ROPE_DARK, 0.8)


def render():
    background()
    hamster_house()
    plate_and_crumbs()
    croissant()
    rope()
    hamster()
    # box-downsample SS x SS blocks to the final size
    out = bytearray(SIZE * SIZE * 3)
    n = SS * SS
    for y in range(SIZE):
        for x in range(SIZE):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            o = (y * SIZE + x) * 3
            out[o], out[o + 1], out[o + 2] = r // n, g // n, b // n
    return bytes(out)


def png_bytes(rgb):
    raw = b"".join(b"\x00" + rgb[y * SIZE * 3:(y + 1) * SIZE * 3]
                   for y in range(SIZE))

    def chunk(tag, data):
        body = tag + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    assert len(data) <= 1024 * 1024, "entry.png over the 1 MiB gate"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as fh:
        fh.write(data)
    print(f"wrote {path}: {SIZE}x{SIZE} PNG, {len(data)} bytes, no text")


if __name__ == "__main__":
    main()
