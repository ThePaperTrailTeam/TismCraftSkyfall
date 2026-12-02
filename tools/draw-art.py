"""Draw the TC's Skyfall icon and banner as minimal pixel art.

Usage: python3 tools/draw-art.py <folder>

Writes icon-512.png, icon-256.png, icon-64.png and banner.png.
A feather falls through the middle. The light sky above and the dark sky
below are the layers that you climb up into and fall down into. A few dots
show how the feather swings as it falls. The art is drawn on a
small grid, one color for each pixel, and then made larger with no
smoothing. Only the standard library.
"""
import math
import pathlib
import struct
import sys
import zlib

UP = (110, 160, 232)      # the sky above
DOWN = (44, 36, 96)       # the sky below
OUTLINE = (22, 16, 38)
FEATHER = (250, 246, 238)
SHADE = (184, 192, 228)
QUILL = (238, 196, 112)
TRAIL = (214, 228, 255)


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


def background(w, h):
    """The light sky above, the dark sky below, and one row of dither between."""
    img = []
    for y in range(h):
        row = []
        for x in range(w):
            if y < h // 2 - 1:
                c = UP
            elif y > h // 2:
                c = DOWN
            else:
                c = UP if (x + y) % 2 else DOWN
            row.append(c)
        img.append(row)
    return img


def feather(img, tail, tip, width):
    """Draw a feather from the end of its quill (`tail`) to its tip.

    The vane is wide in the middle and thin at the two ends. One side is
    wider than the other, and two small cuts in the vane make it look like
    a real feather.
    """
    (x0, y0), (x1, y1) = tail, tip
    length = math.hypot(x1 - x0, y1 - y0)
    ax, ay = (x1 - x0) / length, (y1 - y0) / length   # along the quill
    nx, ny = -ay, ax                                  # across the quill
    h, w = len(img), len(img[0])
    shape = {}
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5 - x0, y + 0.5 - y0
            t = (px * ax + py * ay) / length
            d = px * nx + py * ny
            if not 0 <= t <= 1:
                continue
            if t < 0.22:
                if abs(d) < 0.6:
                    shape[(x, y)] = QUILL
                continue
            s = (t - 0.22) / 0.78
            profile = math.sin(math.pi * s ** 0.75)
            left, right = width * 1.15 * profile, width * 0.8 * profile
            if not -left <= d <= right:
                continue
            # The cuts in the vane
            if 0.5 < t < 0.56 and d > right - 1.6:
                continue
            if 0.36 < t < 0.42 and d < -left + 1.6:
                continue
            if abs(d) < 0.6 and t < 0.92:
                shape[(x, y)] = QUILL
            elif d < -left + 1.4:
                shape[(x, y)] = SHADE
            else:
                shape[(x, y)] = FEATHER
    for (x, y), c in shape.items():
        img[y][x] = c
    # The outline goes round the vane, but not round the bare quill.
    for y in range(h):
        for x in range(w):
            if (x, y) in shape:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if shape.get((x + dx, y + dy)) in (FEATHER, SHADE):
                    img[y][x] = OUTLINE
                    break


def dots(img, points):
    """Single pixels of light, placed by hand, that show how the feather swings."""
    for x, y in points:
        img[y][x] = TRAIL


def icon():
    img = background(32, 32)
    dots(img, [(14, 1), (13, 3), (14, 5), (16, 6), (5, 14), (4, 17), (5, 20)])
    feather(img, (8, 27), (24, 5), 4.2)
    return img


def banner():
    img = background(96, 30)
    dots(img, [(46, 0), (45, 2), (46, 4), (48, 5), (38, 13), (37, 16), (38, 19),
               (60, 18), (61, 21), (60, 24)])
    feather(img, (41, 27), (56, 4), 4.0)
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
