#!/usr/bin/env python3
"""Draw prism/cobblecrew.png: the Prism instance icon (original pixel art).

A cobblestone block with a red top band and a white "CC". Drawn at 32x32 and
scaled 4x with nearest-neighbour, so it stays crisp. Needs Pillow.
    python3 prism/make-icon.py && python3 prism/build-instance.py
"""
import pathlib
import random
from PIL import Image

OUT = pathlib.Path(__file__).resolve().parent / "cobblecrew.png"
N = 32
rng = random.Random(7)  # fixed seed: same icon every build

STONE = [(92, 92, 96), (112, 112, 116), (128, 128, 132), (146, 146, 150)]
RED = [(176, 44, 44), (198, 58, 52), (214, 76, 66)]
EDGE = (40, 40, 44)
WHITE, SHADOW = (246, 246, 240), (52, 30, 30)

img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
px = img.load()

# cobblestone: a few 'stones' (rounded blobs) on a darker mortar
for y in range(N):
    for x in range(N):
        px[x, y] = STONE[0] + (255,)
for _ in range(60):
    cx, cy, r = rng.randrange(N), rng.randrange(N), rng.choice([2, 3, 3, 4])
    shade = rng.choice(STONE[1:])
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if 0 <= x < N and 0 <= y < N and (x - cx) ** 2 + (y - cy) ** 2 <= r * r - 1:
                px[x, y] = shade + (255,)

# red band across the top third
for y in range(2, 12):
    for x in range(N):
        px[x, y] = RED[(x * 3 + y * 5 + rng.randrange(2)) % 3] + (255,)
for x in range(N):
    px[x, 12] = EDGE + (255,)

# block outline with a bevel
for i in range(N):
    for (x, y) in ((i, 0), (i, N - 1), (0, i), (N - 1, i)):
        px[x, y] = EDGE + (255,)
for i in range(1, N - 1):
    px[i, 1] = tuple(min(255, c + 40) for c in px[i, 1][:3]) + (255,)
    px[1, i] = tuple(min(255, c + 30) for c in px[1, i][:3]) + (255,)

# "CC" in a 5x7 pixel font, white with a 1px drop shadow, on the stone part
C = ["01111", "10000", "10000", "10000", "10000", "10000", "01111"]
def glyph(ox, oy):
    for gy, row in enumerate(C):
        for gx, bit in enumerate(row):
            if bit == "1":
                for dx in (0, 1):  # 2px wide strokes
                    x, y = ox + gx * 2 + dx, oy + gy * 2
                    for dy in (0, 1):
                        if y + dy + 1 < N - 1 and x + 1 < N - 1:
                            px[x + 1, y + dy + 1] = SHADOW + (255,)
                for dx in (0, 1):
                    for dy in (0, 1):
                        px[ox + gx * 2 + dx, oy + gy * 2 + dy] = WHITE + (255,)
glyph(4, 15)
glyph(17, 15)

img.resize((N * 4, N * 4), Image.NEAREST).save(OUT)
print(f"wrote {OUT}")
