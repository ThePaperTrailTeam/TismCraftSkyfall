"""Draw the TC's Skyfall icon and banner as minimal pixel art.

Usage: python3 tools/draw-art.py <folder>

Writes icon-512.png, icon-256.png, icon-64.png and banner.png.
The art is an hourglass. The upper bulb holds the bright sky and the
block. Bits of the block fall through the neck into the lower bulb, which
holds the dark sky and a small floating island. The art is drawn on a
small grid, one color for each pixel, and then made larger with no
smoothing. Only the standard library.
"""
import pathlib
import struct
import sys
import zlib

NIGHT = (26, 22, 52)
STAR = (220, 216, 250)
WOOD = (150, 98, 56)
WOOD_DARK = (96, 60, 36)
GLASS = (190, 220, 246)
SKY_TOP, SKY_LOW = (140, 200, 248), (104, 160, 232)
DEEP_TOP, DEEP_LOW = (62, 50, 126), (40, 30, 86)
GRASS, GRASS_DARK = (112, 194, 76), (74, 150, 56)
DIRT, DIRT_DARK = (140, 100, 66), (104, 72, 48)
CLOUD = (250, 250, 255)
OUTLINE = (20, 14, 34)


def png(path, img, scale):
    h, w = len(img), len(img[0])
    raw = bytearray()
    for y in range(h * scale):
        raw.append(0)
        row = img[y // scale]
        for x in range(w * scale):
            raw.extend(row[x // scale] + (255,))

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    pathlib.Path(path).write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w * scale, h * scale, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def canvas(w, h, stars):
    img = [[NIGHT] * w for _ in range(h)]
    for x, y in stars:
        img[y][x] = STAR
    return img


# The half width of the inside of a bulb, row by row from the top of the
# upper bulb to the neck. The lower bulb is the same, upside down.
BULB = [6, 7, 7, 7, 7, 6, 6, 5, 4, 3, 2, 1]


def hourglass(img, cx, top):
    """Draw the hourglass. The middle of it is between columns cx and cx + 1."""
    rows = BULB + BULB[::-1]
    glass_top = top + 2
    inside = set()
    for i, half in enumerate(rows):
        y = glass_top + i
        upper = i < len(BULB)
        for x in range(cx - half + 1, cx + half + 1):
            inside.add((x, y))
            if upper:
                img[y][x] = SKY_TOP if i < 5 else SKY_LOW
            else:
                img[y][x] = DEEP_TOP if i < len(rows) - 6 else DEEP_LOW
    # The glass: one row of pixels round the inside
    for (x, y) in inside:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + dx, y + dy)
            if p not in inside and glass_top <= p[1] < glass_top + len(rows):
                img[p[1]][p[0]] = GLASS
    # The frame: a bar at the top and the bottom, and a post at each side
    bottom = glass_top + len(rows)
    width = max(BULB) + 3
    for y in (top, top + 1, bottom, bottom + 1):
        for x in range(cx - width, cx + width + 2):
            img[y][x] = WOOD if y in (top, bottom) else WOOD_DARK
    for y in range(top + 2, bottom):
        img[y][cx - width + 1] = WOOD_DARK
        img[y][cx + width] = WOOD_DARK
    for x in (cx - width, cx + width + 1):
        for y in (top, top + 1, bottom, bottom + 1):
            img[y][x] = OUTLINE
    return glass_top, bottom


def stamp(img, cx, top, rows, colors):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                img[top + y][cx - 2 + x] = colors[ch]


def block(img, cx, top):
    """A small grass block with an outline."""
    stamp(img, cx, top, [
        "..KK..",
        "KKGGKK",
        "KgGGhK",
        "KgDdhK",
        "KDDddK",
        ".KKKK.",
    ], {"G": GRASS, "g": GRASS_DARK, "h": GRASS_DARK, "D": DIRT, "d": DIRT_DARK, "K": OUTLINE})


def island(img, cx, top):
    """A small floating island at the bottom of the lower bulb."""
    stamp(img, cx, top, [
        "GGGGGG",
        "gDDdDd",
        ".DDdd.",
        "..Dd..",
    ], {"G": GRASS, "g": GRASS_DARK, "D": DIRT, "d": DIRT_DARK})


def cloud(img, x, y):
    for dx, dy in ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1), (3, 1)):
        img[y + dy][x + dx] = CLOUD


def fall(img, cx, y0, y1):
    """Bits of the block that fall through the neck, with gaps between them."""
    for i, y in enumerate(range(y0, y1)):
        if i % 3 != 2:
            img[y][cx + (i // 3) % 2] = GRASS if (i // 3) % 2 else DIRT


def draw(img, cx, top):
    glass_top, bottom = hourglass(img, cx, top)
    cloud(img, cx - 5, glass_top + 1)
    block(img, cx, glass_top + 4)
    fall(img, cx, glass_top + 10, bottom - 4)
    island(img, cx, bottom - 4)


def icon():
    img = canvas(32, 32, [(3, 4), (28, 6), (4, 20), (27, 25), (2, 29), (29, 15)])
    draw(img, 15, 2)
    return img


def banner():
    img = canvas(96, 30, [(6, 5), (14, 22), (22, 9), (31, 26), (40, 4), (60, 26),
                          (66, 7), (75, 20), (83, 4), (90, 24), (52, 28), (10, 14)])
    draw(img, 47, 1)
    # Two far islands: one high on the left, one low on the right
    island(img, 20, 7)
    island(img, 76, 19)
    return img


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    art = icon()
    png(out / "icon-512.png", art, 16)
    png(out / "icon-256.png", art, 8)
    png(out / "icon-64.png", art, 2)
    png(out / "banner.png", banner(), 16)


if __name__ == "__main__":
    main()
