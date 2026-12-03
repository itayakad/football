"""Generate the game's pixel-art assets.

Every sprite is defined here, either as a character grid or drawn procedurally,
using one shared palette. Run from the frontend folder:

    python3 scripts/pixel/build_sprites.py

PNGs are written to assets/pixel/ upscaled with nearest-neighbour so they stay crisp.
"""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))

OUT = Path(__file__).resolve().parents[2] / "assets" / "pixel"

# ---------------------------------------------------------------- palette
P = {
    "k": (20, 22, 34),       # outline / ink
    "K": (44, 48, 66),       # dark ink
    "w": (246, 246, 240),    # white
    "W": (200, 204, 214),    # off-white shade
    "g": (168, 172, 184),    # gray
    "G": (110, 114, 130),    # dark gray
    "b": (36, 96, 214),      # team blue
    "B": (22, 58, 148),      # blue shade
    "l": (96, 160, 255),     # blue light
    "r": (214, 48, 52),      # red
    "R": (140, 26, 34),      # red shade
    "y": (252, 196, 36),     # gold
    "Y": (196, 128, 20),     # gold shade
    "o": (255, 236, 140),    # gold highlight
    "f": (72, 170, 52),      # field green
    "F": (44, 120, 36),      # field shade
    "s": (236, 178, 128),    # skin light
    "S": (196, 136, 92),     # skin light shade
    "t": (176, 112, 64),     # skin medium
    "T": (138, 84, 46),      # skin medium shade
    "d": (112, 68, 40),      # skin dark
    "D": (80, 46, 26),       # skin dark shade
    "h": (232, 184, 76),     # hair blond
    "H": (176, 128, 48),     # hair blond shade
    "n": (40, 28, 24),       # hair black
    "N": (70, 50, 40),       # hair dark brown
    "x": (28, 40, 58),       # window glass
    "X": (52, 74, 102),      # glass glint
    "m": (150, 60, 60),      # mouth
}


def rgba(c, a=255):
    return (*P[c], a) if isinstance(c, str) else (*c, a)


# ---------------------------------------------------------------- helpers
def canvas(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def grid(rows: list[str], pal=P) -> Image.Image:
    w = len(rows[0])
    for r in rows:
        assert len(r) == w, f"ragged row {r!r} ({len(r)} != {w})"
    im = canvas(w, len(rows))
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch not in ". ":
                im.putpixel((x, y), (*pal[ch], 255))
    return im


def outline(im: Image.Image, color="k", pad=1) -> Image.Image:
    """Pad the sprite and draw a 1px outline around every opaque pixel."""
    w, h = im.size
    out = canvas(w + pad * 2, h + pad * 2)
    out.paste(im, (pad, pad))
    src = out.copy()
    for y in range(out.height):
        for x in range(out.width):
            if src.getpixel((x, y))[3]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < out.width and 0 <= ny < out.height and src.getpixel((nx, ny))[3]:
                    out.putpixel((x, y), rgba(color))
                    break
    return out


def fit(im: Image.Image, w, h) -> Image.Image:
    c = canvas(w, h)
    c.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im)
    return c


def rect(im, x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(im.height, y1 + 1)):
        for x in range(max(0, x0), min(im.width, x1 + 1)):
            im.putpixel((x, y), rgba(c) if isinstance(c, str) else c)


def px(im, x, y, c):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), rgba(c))


def save(im: Image.Image, name: str, scale: int):
    OUT.mkdir(parents=True, exist_ok=True)
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(OUT / f"{name}.png")
    print(f"  {name}.png  {im.width}x{im.height} @x{scale}")


# ---------------------------------------------------------------- fonts
FONT3 = {  # 3x5
    "N": ["X..X", "XX.X", "X.XX", "X..X", "X..X"],
    "E": ["XXX", "X..", "XX.", "X..", "XXX"],
    "X": ["X.X", "X.X", ".X.", "X.X", "X.X"],
    "T": ["XXX", ".X.", ".X.", ".X.", ".X."],
    "O": ["XXX", "X.X", "X.X", "X.X", "XXX"],
    "P": ["XX.", "X.X", "XX.", "X..", "X.."],
    "1": [".X", "XX", ".X", ".X", ".X"],
    "2": ["XX.", "..X", ".X.", "X..", "XXX"],
    " ": ["..", "..", "..", "..", ".."],
}
FONT5 = {  # 5x7
    "F": ["XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "X...."],
    "O": [".XXX.", "X...X", "X...X", "X...X", "X...X", "X...X", ".XXX."],
    "T": ["XXXXX", "..X..", "..X..", "..X..", "..X..", "..X..", "..X.."],
    "B": ["XXXX.", "X...X", "X...X", "XXXX.", "X...X", "X...X", "XXXX."],
    "A": [".XXX.", "X...X", "X...X", "XXXXX", "X...X", "X...X", "X...X"],
    "L": ["X....", "X....", "X....", "X....", "X....", "X....", "XXXXX"],
    "G": [".XXXX", "X....", "X....", "X..XX", "X...X", "X...X", ".XXXX"],
    "M": ["X...X", "XX.XX", "X.X.X", "X.X.X", "X...X", "X...X", "X...X"],
    "E": ["XXXXX", "X....", "X....", "XXXX.", "X....", "X....", "XXXXX"],
}


def text(im, s, x, y, c, font=FONT3, gap=1, bold=False):
    for ch in s:
        g = font[ch]
        for gy, row in enumerate(g):
            for gx, v in enumerate(row):
                if v == "X":
                    px(im, x + gx, y + gy, c)
                    if bold:
                        px(im, x + gx + 1, y + gy, c)
        x += len(g[0]) + gap + (1 if bold else 0)
    return x


def text_width(s, font=FONT3, gap=1, bold=False):
    return sum(len(font[ch][0]) + gap + (1 if bold else 0) for ch in s) - gap


# ---------------------------------------------------------------- icons (16x16)
def helmet():
    return grid([
        "..bbbbbbb.....",
        ".blllbbbbbb...",
        "blbbbbbbbbbb..",
        "blbbbbbbbbbbb.",
        "bbbbbbbbbbbbb.",
        "bbbbKKbbbbbbbb",
        "bbbKkkKbbbbggg",
        "bbbKkkKbbbg..g",
        "bbbbKKbbbbgggg",
        "Bbbbbbbbbbg..g",
        ".BBBBBBBBBgggg",
    ])


def trophy():
    return grid([
        ".yyyyyyyyyyyy.",
        "yyyoyyyyyyyYyy",
        "y.yoyyyyyyyY.y",
        "y.yoyyyyyyyY.y",
        ".yyoyyyyyyYYy.",
        "...yoyyyyyYY..",
        "....yyyyyYY...",
        ".....yyyYY....",
        "......yYY.....",
        "......yYY.....",
        "....yyyyyYY...",
        "...yoyyyyyYY..",
        "...YYYYYYYYY..",
    ])


def league():
    return grid([
        "bbbbbbbbbbbbbb",
        "bbwbbbwwbbbwbb",
        "bwwwbwwwwbwwwb",
        "bbwbbbwwbbbwbb",
        "bbbbbbbbbbbbbb",
        "bbbbbwwwwrrrrr",
        "bbbbbwwwwrrrrr",
        "bbbbbwwwwrrrrr",
        ".bbbbwwwwrrrr.",
        "..bbbwwwwrrr..",
        "...bbwwwwrr...",
        "....bwwwwr....",
        ".....wwww.....",
        "......ww......",
    ])


def team():
    im = grid([
        "...bbbw..wbbb...",
        ".bbbbbbwwbbbbbb.",
        "bbbbbbbbbbbbbbbb",
        "bbbbbbbbbbbbbbbb",
        "BBbbbbbbbbbbbbBB",
        "...bbbbbbbbbb...",
        "...bbbbbbbbbb...",
        "...bbbbbbbbbb...",
        "...bbbbbbbbbb...",
        "...bbbbbbbbbb...",
        "...bbbbbbbbbb...",
        "...BBBBBBBBBB...",
    ])
    text(im, "12", 5, 5, "w")
    return im


def head7(hair, shirt, skin="s"):
    rows = [
        ".hhhhh.",
        "hhhhhhh",
        "hsssssh",
        "skssskS",
        "sssssss",
        ".ssmss.",
        "..sss..",
        "ccccccc",
        "ccccccc",
    ]
    rows = [r.replace("h", hair).replace("c", shirt).replace("s", skin) for r in rows]
    return grid(rows)


def friends():
    im = canvas(15, 9)
    a = head7("N", "b")
    b = head7("n", "r", "t")
    im.paste(a, (0, 0), a)
    im.paste(b, (8, 0), b)
    return im


def stadium():
    im = canvas(15, 14)
    cx, cy = 7, 8.5
    for y in range(im.height):
        for x in range(im.width):
            dx, dy = (x - cx) / 7.5, (y - cy) / 4.6
            if dx * dx + dy * dy <= 1:
                im.putpixel((x, y), rgba("g"))
            ix, iy = (x - cx) / 5.0, (y - cy + 0.5) / 2.6
            if ix * ix + iy * iy <= 1:
                im.putpixel((x, y), rgba("f" if x % 2 else "F"))
    # front wall gives depth
    for x in range(im.width):
        for y in range(int(cy) + 2, im.height):
            dx = (x - cx) / 7.5
            if dx * dx <= 1 and y <= cy + 4.6 * math.sqrt(max(0, 1 - dx * dx)) + 1:
                im.putpixel((x, y), rgba("G" if (x + y) % 3 else "g"))
    for x in (3, 7, 11):  # yard lines
        px(im, x, 8, "w")
    for x, flag in ((2, "r"), (7, "y"), (12, "r")):
        for y in range(0, 5):
            px(im, x, y, "W")
        px(im, x + 1, 0, flag)
        px(im, x + 1, 1, flag)
    return im


def settings():
    im = canvas(15, 15)
    c = 7
    for y in range(15):
        for x in range(15):
            dx, dy = x - c, y - c
            r = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            tooth = (math.cos(a * 8) > 0.35)
            outer = 7.2 if tooth else 5.4
            if 2.4 < r <= outer:
                shade = "W" if dy + dx < -3 else ("G" if dy + dx > 3 else "g")
                im.putpixel((x, y), rgba(shade))
    return im


# ---------------------------------------------------------------- player heads (12x14)
HEAD_BASE = [
    "............",
    "............",
    "............",
    ".hhsssssshh.",
    ".ssksssskss.",
    ".ssssssssss.",
    "esssssssssse",
    ".ssssmmssss.",
    "..ssssssss..",
    "...ssssss...",
    "jjjjwsswjjjj",
    "jjjjjwwjjjjj",
    "jjjjjjjjjjjj",
    "jJjjjjjjjjJj",
]
HAIR = {
    "short": ["...hhhhhh...", "..hhhhhhhh..", ".hhhhhhhhhh.", ".hhsssssshh."],
    "afro": ["..hhhhhhhh..", ".hhhhhhhhhh.", "hhhhhhhhhhhh", "hhsssssssshh"],
    "part": ["....hhhhh...", "..hhhhhhhhh.", ".hhhhhhhhhhh", ".hssssssshhh"],
}


def player_head(hair_style, hair, hair_shade, skin, skin_shade):
    rows = HAIR[hair_style] + HEAD_BASE[4:]
    rows = [r[:12] for r in rows]
    pal = dict(P)
    pal["h"], pal["s"], pal["e"] = P[hair], P[skin], P[skin_shade]
    pal["j"], pal["J"] = P["b"], P["w"]
    im = grid(rows, pal)
    # shade the hair's lower edge
    for x in range(12):
        for y in range(4):
            if im.getpixel((x, y))[:3] == P[hair] and (y == 3 or x in (0, 1, 10, 11)):
                im.putpixel((x, y), rgba(hair_shade))
    return im


# ---------------------------------------------------------------- bus (96x34)
def bus():
    im = canvas(96, 34)
    rect(im, 3, 2, 92, 26, "b")
    rect(im, 4, 1, 91, 1, "b")
    rect(im, 4, 2, 91, 3, "l")          # roof highlight
    rect(im, 3, 21, 92, 22, "w")        # side stripe
    rect(im, 3, 23, 92, 26, "B")        # skirt
    rect(im, 40, 0, 50, 0, "G")         # roof vent
    # windows matching TeamBus WINDOW_POSITIONS
    for i in range(6):
        x0 = 8 + 12 * i
        w = 10 if i < 5 else 7
        rect(im, x0, 5, x0 + w - 1, 17, "x")
        px(im, x0 + 1, 6, "X")
        px(im, x0 + 2, 6, "X")
        px(im, x0 + 1, 7, "X")
    rect(im, 80, 5, 90, 17, "X")         # windshield
    rect(im, 81, 6, 82, 8, "l")
    rect(im, 91, 5, 92, 17, "B")
    px(im, 92, 19, "y"); px(im, 92, 20, "y")   # headlight
    px(im, 3, 19, "r"); px(im, 3, 20, "r")     # tail light
    # team mark on the side
    for i, row in enumerate(["w...w", ".w.w.", "..w.."]):
        for j, v in enumerate(row):
            if v == "w":
                px(im, 44 + j, 22 + i + 1, "w")
    rect(im, 36, 24, 42, 24, "w"); rect(im, 50, 24, 56, 24, "w")
    # wheels
    for wx in (20, 74):
        for y in range(18, 34):
            for x in range(wx - 8, wx + 9):
                d = math.hypot(x - wx, y - 27)
                if d <= 7.5 and y >= 20:
                    px(im, x, y, "x")       # wheel well
        for y in range(20, 34):
            for x in range(wx - 7, wx + 8):
                d = math.hypot(x - wx, y - 27)
                if d <= 6.2:
                    px(im, x, y, "k" if d > 4.5 else ("K" if d > 2.6 else ("g" if d > 1.2 else "G")))
    return outline(im)


# ---------------------------------------------------------------- panel (126x40)
def panel():
    w, h = 126, 40
    im = canvas(w, h)
    for y in range(h):
        for x in range(w):
            cut = 3
            if (x < cut and y < cut - x) or (x >= w - cut and y < x - (w - cut - 1)):
                continue
            if (x < cut and y >= h - (cut - x)) or (x >= w - cut and y >= h - (x - (w - cut - 1))):
                continue
            band = (14, 30, 66) if y < h * 0.45 else (10, 22, 50)
            im.putpixel((x, y), (*band, 255))
    # border: outer dark, inner bright
    src = im.copy()
    for y in range(h):
        for x in range(w):
            if not src.getpixel((x, y))[3]:
                continue
            edge = any(
                not (0 <= x + dx < w and 0 <= y + dy < h) or not src.getpixel((x + dx, y + dy))[3]
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            )
            if edge:
                im.putpixel((x, y), rgba("k"))
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if im.getpixel((x, y))[:3] != P["k"] and any(
                im.getpixel((x + dx, y + dy))[:3] == P["k"] and im.getpixel((x + dx, y + dy))[3]
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
            ):
                im.putpixel((x, y), rgba("l" if y < h // 2 else "b"))
    # scanline sheen
    for x in range(4, w - 4, 2):
        px(im, x, 3, "B")
    label = "NEXT OPPONENT"
    tx = w - 14 - text_width(label)  # right-aligned: the week counter sits on the left
    text(im, label, tx, 5, "l")
    for i, row in enumerate(["..X..", "...X.", "XXXXX", "...X.", "..X.."]):
        for j, v in enumerate(row):
            if v == "X":
                px(im, w - 11 + j, 5 + i, "w")
    return im


# ---------------------------------------------------------------- button (48x33)
def button():
    w, h = 48, 33
    im = canvas(w, h)
    for y in range(h):
        for x in range(w):
            if (x, y) in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
                continue
            edge = x in (0, w - 1) or y in (0, h - 1)
            bevel_hi = x in (1, 2) or y in (1, 2)
            bevel_lo = x in (w - 2, w - 3) or y in (h - 2, h - 3)
            if edge:
                c = "K"
            elif bevel_lo:
                c = "G"
            elif bevel_hi:
                c = "w"
            else:
                c = "W" if (x + y) % 4 else "g"
            im.putpixel((x, y), rgba(c))
    return im


# ---------------------------------------------------------------- logo
def star5(im, x, y, c):
    for j, row in enumerate(["..X..", ".XXX.", "XXXXX", ".XXX.", "X...X"]):
        for i, v in enumerate(row):
            if v == "X":
                px(im, x + i, y + j, c)


def logo():
    top, bottom = "FOOTBALL", "GAME"
    tw = text_width(top, FONT5, 1, bold=True)
    bw = text_width(bottom, FONT5, 1, bold=True)
    w = tw + 2
    h = 7 + 2 + 7 + 2
    face = canvas(w, h)
    text(face, top, 1, 1, "w", FONT5, 1, bold=True)
    bx = (w - bw) // 2
    text(face, bottom, bx, 10, "w", FONT5, 1, bold=True)
    # shade lower half of each letter row
    for y in range(h):
        for x in range(w):
            if face.getpixel((x, y))[3] and (y in (6, 7, 15, 16)):
                face.putpixel((x, y), rgba("W"))
    # drop shadow
    shadowed = canvas(w + 1, h + 1)
    sh = Image.new("RGBA", face.size, rgba("B"))
    shadowed.paste(sh, (1, 1), face)
    shadowed.paste(face, (0, 0), face)
    star5(shadowed, bx - 13, 11, "r")
    star5(shadowed, bx - 7, 11, "w")
    star5(shadowed, bx + bw + 2, 11, "w")
    star5(shadowed, bx + bw + 8, 11, "b")
    return outline(shadowed)


# ---------------------------------------------------------------- background (192x128)
def background():
    w, h = 192, 128
    im = canvas(w, h)
    sky = [(70, 150, 240), (86, 164, 246), (104, 178, 250), (124, 192, 252), (148, 206, 254)]
    horizon = 84
    for y in range(horizon):
        band = sky[min(len(sky) - 1, y * len(sky) // horizon)]
        for x in range(w):
            im.putpixel((x, y), (*band, 255))
    cloud = ["..wwww....", ".wwwwwww..", "wwwwwwwwww", ".WWWWWWWW."]
    for cx, cy in ((14, 12), (70, 22), (130, 8), (168, 30), (40, 40), (104, 46)):
        for j, row in enumerate(cloud):
            for i, v in enumerate(row):
                if v != ".":
                    px(im, cx + i, cy + j, v)
    # skyline
    import random
    rnd = random.Random(7)
    x = 0
    while x < w:
        bw_, bh = rnd.randint(4, 9), rnd.randint(4, 14)
        for yy in range(horizon - bh, horizon):
            for xx in range(x, min(w, x + bw_)):
                im.putpixel((xx, yy), (78, 118, 176, 255))
        for yy in range(horizon - bh + 2, horizon - 1, 3):
            for xx in range(x + 1, min(w, x + bw_ - 1), 2):
                im.putpixel((xx, yy), (156, 196, 236, 255))
        x += bw_ + rnd.randint(0, 2)
    # tree line
    for x in range(w):
        top = horizon - 3 + int(2 * math.sin(x * 0.9) + 1.5 * math.sin(x * 0.37))
        for y in range(top, horizon + 6):
            im.putpixel((x, y), rgba("F" if y > top + 1 or x % 3 else "f"))
    # road
    rect(im, 0, horizon + 6, w - 1, horizon + 11, "G")
    rect(im, 0, horizon + 6, w - 1, horizon + 6, "g")
    for x in range(0, w, 10):
        rect(im, x, horizon + 9, x + 4, horizon + 9, "W")
    # grass
    for y in range(horizon + 12, h):
        stripe = ((y - horizon) // 6) % 2
        for x in range(w):
            c = "f" if stripe else (62, 156, 44)
            im.putpixel((x, y), rgba(c) if isinstance(c, str) else (*c, 255))
            if (x * 7 + y * 13) % 29 == 0:
                im.putpixel((x, y), rgba("F"))
    return im


def ui_icons():
    from ui_icons import ALIASES, GLYPHS
    icon_dir = OUT / "ui"
    icon_dir.mkdir(parents=True, exist_ok=True)
    for name, rows in GLYPHS.items():
        assert len(rows) == 9, name
        pal = dict(P)
        pal["#"] = (255, 255, 255)
        grid(rows, pal).resize((72, 72), Image.NEAREST).save(icon_dir / f"{name}.png")
    # TypeScript map so PixelIcon can require() each glyph statically.
    names = sorted(GLYPHS)
    lines = ["// Generated by scripts/pixel/build_sprites.py — do not edit.", "export const uiGlyphs = {"]
    lines += [f"  '{n}': require('../../../assets/pixel/ui/{n}.png')," for n in names]
    lines += ["} as const;", "", "export const uiGlyphAliases = {"]
    lines += [f"  '{a}': '{t}'," for a, t in ALIASES.items()]
    lines += ["} as const;", ""]
    ts = Path(__file__).resolve().parents[2] / "src" / "components" / "pixel" / "uiGlyphs.ts"
    ts.write_text("\n".join(lines))
    print(f"  ui/ {len(names)} glyphs + uiGlyphs.ts")


def app_icons():
    root = OUT.parent
    hel = fit(outline(helmet()), 16, 16)
    # square app icon: helmet on striped field
    icon = canvas(32, 32)
    for y in range(32):
        for x in range(32):
            icon.putpixel((x, y), rgba("f" if (y // 4) % 2 else "F"))
    big = hel.resize((32, 32), Image.NEAREST)
    icon.paste(big, (0, 0), big)
    icon.resize((1024, 1024), Image.NEAREST).save(root / "icon.png")
    adaptive = canvas(32, 32)
    adaptive.paste(hel, (8, 8), hel)  # keep inside Android's safe zone
    adaptive.resize((1024, 1024), Image.NEAREST).save(root / "adaptive-icon.png")
    hel.resize((48, 48), Image.NEAREST).save(root / "favicon.png")
    lg = logo()
    lg.resize((lg.width * 16, lg.height * 16), Image.NEAREST).save(root / "splash-icon.png")
    print("  app icon, adaptive icon, favicon, splash")


# ---------------------------------------------------------------- screen backdrops
def screen_tile():
    """Default backdrop: deep navy with a faint pixel dither, tiles seamlessly."""
    im = canvas(16, 16)
    for y in range(16):
        for x in range(16):
            im.putpixel((x, y), (14, 26, 51, 255))
    for x, y in ((2, 3), (10, 1), (6, 9), (13, 12), (1, 13), (9, 6)):
        im.putpixel((x, y), (22, 38, 72, 255))
    return im


def bus_interior():
    """Top-down slice of the team bus: wall + window, seat pair, aisle, seat pair,
    window + wall. One seat row tall, so it repeats down a scrolling screen."""
    w, h = 64, 22
    im = canvas(w, h)
    body, body_hi = (28, 70, 160), (44, 96, 200)
    glass, glass_hi = (24, 36, 56), (60, 86, 120)
    seat, seat_hi, seat_back = (150, 40, 46), (190, 64, 66), (96, 24, 32)
    floor, ridge = (46, 50, 64), (58, 63, 80)
    frame = (16, 20, 34)

    def fill(x0, y0, x1, y1, c):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                im.putpixel((x, y), (*c, 255))

    # aisle floor with ridges
    fill(0, 0, w - 1, h - 1, floor)
    for y in range(1, h, 3):
        fill(26, y, 37, y, ridge)
    # walls with a window per seat row
    for x0, x1 in ((0, 3), (60, 63)):
        fill(x0, 0, x1, h - 1, body)
        fill(x0 + 1, 3, x1 - 1, 16, glass)
        im.putpixel((x0 + 1, 4), (*glass_hi, 255))
        im.putpixel((x0 + 1, 5), (*glass_hi, 255))
    fill(3, 0, 3, h - 1, body_hi)
    fill(60, 0, 60, h - 1, body_hi)
    # seat pairs: backrest along the top, cushion below, dark frame around
    for x0 in (5, 15, 39, 49):
        fill(x0, 1, x0 + 9, 18, frame)
        fill(x0 + 1, 2, x0 + 8, 5, seat_back)
        fill(x0 + 1, 6, x0 + 8, 17, seat)
        fill(x0 + 1, 6, x0 + 8, 6, seat_hi)
        fill(x0 + 1, 7, x0 + 1, 17, seat_hi)
    # grab rail on the aisle-side seat corners
    for x in (25, 38):
        fill(x, 2, x, 4, (190, 196, 210))
    return im


def main():
    print(f"writing to {OUT}")
    save(screen_tile(), "screen_tile", 4)
    row = bus_interior()
    strip = canvas(row.width, row.height * 14)  # tall enough to cover a phone screen
    for i in range(14):
        strip.paste(row, (0, i * row.height))
    save(strip, "bus_interior", 6)
    ui_icons()
    app_icons()
    for name, fn in [("helmet", helmet), ("trophy", trophy), ("league", league),
                     ("team", team), ("friends", friends), ("stadium", stadium),
                     ("settings", settings)]:
        save(fit(outline(fn()), 16, 16), name, 8)
    heads = [
        ("short", "h", "H", "s", "S"),
        ("afro", "n", "N", "d", "D"),
        ("part", "N", "n", "t", "T"),
    ]
    for i, spec in enumerate(heads, 1):
        save(player_head(*spec), f"player_head_{i}", 8)
    save(bus(), "bus", 8)
    save(panel(), "panel", 6)
    save(button(), "button", 6)
    save(logo(), "game_logo", 8)
    save(background(), "background_day", 6)


if __name__ == "__main__":
    main()
