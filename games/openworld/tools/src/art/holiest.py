"""The Holiest (holiest, finale.ts buildHoliest), Astra's crypt under the Most Holy Hall, from the user's sheets and mock-up
(2026-12-04): holiest/sheet.png (the arcade's panels and pillar, the bier, the medallion of the Five, the spandrel, the
diamond, the rock, the ledge), holiest/channels.png (the five channels, straight and turning), holiest/ref.png. In the
crypts' series' manner (beneath-altar.py): the user's pictures taken as painted at four pixels to the game's one
(crypt_cut.py); the floor the map's own marble.

- The crypt (`holiest_crypt`, Buildings/Holiest.png, drawn as ground over the whole map), read from the map's own cells
  (public/world/maps/holiest.json: its marble is the floor, its walls the wall): the rock of the user's sheet beyond the
  walls; the walls round the floor white stone, their ledge with its gold line along the floor and a square block at
  each step of their outer edge; along the north the arcade in three tiers — panels of the quatrefoil and of the
  instruments' niches between pillars, the frieze of small arches at its foot; the niches of the west and east walls;
  the five channels running into the bier, the thorns through it; the step down from the bier's floor; the medallion of
  the Five in the middle of the floor, the spandrels in its corners, the diamonds.
- The bier (Fixtures/Holiest.png, the theme `holiest`): the user's white bier, its top worn hollow; the niches and the
  channels drawn by the crypt's picture (their own looks nothing).

    python3 games/openworld/tools/src/art/holiest.py      (after the map is made: gen:world)
"""
from __future__ import annotations

import json

import numpy as np
from PIL import Image

from crypt_cut import ART, K, T, sheet, taken
from crypt_kit import GAME, LSW, column, hsh, paste, rgb

OWN = sheet(ART / 'holiest/sheet.png')
CH = sheet(ART / 'holiest/channels.png')
MAP = GAME / 'public/world/maps/holiest.json'
INDEX = GAME / 'client/src/holiest.json'
CRYPT_OUT = 'Buildings/Holiest.png'
PIECES_OUT = 'Fixtures/Holiest.png'
P = T * K
W = H = 30
MID = 15.0


def raw(src: np.ndarray, box: tuple[int, int, int, int]) -> np.ndarray:
    """A piece of a sheet as painted, cropped to what is seen (not yet sized)."""
    x0, y0, x1, y1 = box
    p = src[y0:y1, x0:x1].copy()
    ys, xs = np.nonzero(p[..., 3])
    return p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def size(a: np.ndarray, w: float, h: float) -> np.ndarray:
    """A picture made w by h game pixels (at K), its edge hard."""
    img = Image.fromarray(a).convert('RGBa').resize((max(1, round(w * K)), max(1, round(h * K))), Image.LANCZOS).convert('RGBA')
    out = np.array(img)
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
    return out


def at(img: np.ndarray, cx: float, foot: float) -> tuple[int, int]:
    """Where a picture goes (its top-left, K pixels) for its middle at `cx` and its foot at `foot` (cells)."""
    return round(cx * P - img.shape[1] / 2), round(foot * P) - img.shape[0]


# ------------------------------------------------------------------------------------------------ the pieces
PANEL_Q = raw(OWN, (458, 12, 624, 292))
PANEL_N = raw(OWN, (710, 12, 877, 292))
PILLAR = raw(OWN, (954, 12, 1034, 292))
BIER = taken(OWN, (268, 308, 728, 506), 64)
MEDAL = taken(OWN, (132, 511, 520, 888), 106)
ROCK = raw(OWN, (1202, 603, 1395, 786))
MARBLE = raw(OWN, (973, 610, 1147, 782))
SPANDREL = taken(OWN, (597, 615, 775, 778), 30)
DIAMOND = taken(OWN, (821, 646, 915, 739), 9)
LEDGE = raw(OWN, (91, 897, 754, 994))
FRIEZE = raw(OWN, (1129, 901, 1425, 978))
# the channels: each colour straight across, straight down and turning (from the west, up); the thorns straight down
CHANNEL_ROWS = {'red': 36, 'white': 308, 'dust': 581, 'black': 854}
def channel(colour: str, kind: str) -> np.ndarray:
    y = CHANNEL_ROWS[colour]
    box = {'across': (118, y + 95, 432, y + 200), 'down': (513, y, 611, y + 236), 'turn': (743, y, 969, y + 200)}[kind]
    return raw(CH, box)
THORNS = raw(CH, (513, 1128, 611, 1364))
CW = 0.62                         # a channel's width with its kerbs (cells)

# ------------------------------------------------------------------------------------------------ the map's cells
rows = json.loads(MAP.read_text())['map']['rows']
floor = np.array([[c == 'q' for c in r] for r in rows])
wall = np.array([[c == 'X' for c in r] for r in rows])
# (the niches' cells are drawn as wall: they stand in it)
for x, y in ((8, 3), (21, 3), (14, 3), (3, 11), (26, 11)):
    floor[y, x], wall[y, x] = False, True

C = np.zeros((H * P, W * P, 4), np.uint8)

# the rock: the user's tile (its ink round the edge trimmed, so tiles meet without a seam) laid over all but the floor,
# each 3.3 cells across
tr = round(ROCK.shape[0] * 0.06)
rock_tile = ROCK[tr:-tr, tr:-tr]
rk = size(rock_tile, 3.3 * T, 3.3 * T * rock_tile.shape[0] / rock_tile.shape[1])
# (laid mirrored every other tile, so each edge meets its own reflection and no seam shows)
for j, y in enumerate(range(0, H * P, rk.shape[0])):
    for i, x in enumerate(range(0, W * P, rk.shape[1])):
        t = rk[:, ::-1] if i % 2 else rk
        t = t[::-1] if j % 2 else t
        paste(C, np.ascontiguousarray(t), x, y)
C[..., :3] = (C[..., :3] * 0.85).astype(np.uint8)
C[np.repeat(np.repeat(floor, P, 0), P, 1)] = 0

# the walls: a band of white masonry a cell and a half deep round the floor, following its steps (the arcade's cells
# its own picture's): the user's marble coursed in blocks, inked along its edge on the rock, its shadow thrown there; a
# square block, its flower in it, at each of its outer corners
from scipy import ndimage
floor_px = np.repeat(np.repeat(floor, P, 0), P, 1)
BAND = round(1.5 * P)
band = ndimage.maximum_filter(floor_px, size=2 * BAND + 1) & ~floor_px
yy, xx = np.mgrid[0:H * P, 0:W * P]
band &= ~((yy < 4 * P) & (xx >= 6 * P) & (xx < 24 * P))
# (the user's marble without its ink round the edge, laid mirrored as the rock is)
mtr = round(MARBLE.shape[0] * 0.08)
mt = size(MARBLE[mtr:-mtr, mtr:-mtr], 1.5 * T, 1.5 * T)[..., :3].astype(float)
mt2 = np.concatenate([np.concatenate([mt, mt[:, ::-1]], 1), np.concatenate([mt[::-1], mt[::-1, ::-1]], 1)], 0)
tex = np.tile(mt2, (H * P // mt2.shape[0] + 1, W * P // mt2.shape[1] + 1, 1))[:H * P, :W * P]
tex = tex.mean((0, 1)) + (tex - tex.mean((0, 1))) * 0.45     # (its veins soft, as the mock-up's walls)
course = round(0.5 * P)
joint = (yy % course < K // 2 + 1) | (((xx + (yy // course) * round(0.37 * P)) % round(0.75 * P)) < K // 2 + 1)
stone = tex * 0.96 * np.where(joint, 0.86, 1.0)[..., None]
C[band, :3] = stone[band].clip(0, 255).astype(np.uint8)
C[band, 3] = 255
rockish = ~band & ~floor_px
edge = band & ndimage.binary_dilation(rockish, iterations=K)
C[edge, :3] = np.array([62, 60, 70], np.uint8)
lit = band & ~edge & ndimage.binary_dilation(edge, iterations=K)
C[lit, :3] = np.minimum(C[lit, :3].astype(int) + 22, 255).astype(np.uint8)
shadow = rockish & ndimage.binary_dilation(band, structure=np.array([[0, 0, 0], [0, 1, 0], [0, 1, 1]], bool), iterations=3 * K)
C[shadow, :3] = (C[shadow, :3] * 0.55).astype(np.uint8)
BLOCK = size(raw(LEDGE, (0, 0, 70, LEDGE.shape[0])), 7, 7 * LEDGE.shape[0] / 70)
# (an outer corner: a vertex of the floor's cells with floor in just one of the four cells about it; the band's corner
# a cell and a half out from it)
for vy in range(1, H):
    for vx in range(1, W):
        quad = [floor[vy - 1, vx - 1], floor[vy - 1, vx], floor[vy, vx - 1], floor[vy, vx]]
        if sum(quad) != 1:
            continue
        k = quad.index(True)
        # (away from the floor cell: east if it lies west of the vertex, south if it lies north)
        ax, ay = (1 if k in (0, 2) else -1), (1 if k in (0, 1) else -1)
        cx, cy = vx * P + ax * BAND, vy * P + ay * BAND
        if cy < 4 * P and 6 * P <= cx < 24 * P:
            continue
        paste(C, BLOCK, cx - BLOCK.shape[1] if ax > 0 else cx, cy - BLOCK.shape[0] if ay > 0 else cy)

# the ledge along the floor: the user's ledge, its gold line to the floor, on every wall cell's edge that meets the floor
mid = raw(LEDGE, (75, 0, LEDGE.shape[1] - 75, LEDGE.shape[0]))
LT = 0.32                         # its width (cells)
ledge_s = size(mid, T, LT * T)    # one cell's length, the gold line at its top (toward the floor above it)
for y in range(H):
    for x in range(W):
        if not wall[y, x]:
            continue
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H and floor[ny, nx]):
                continue
            x0, y0 = x * P, y * P
            if dy == 1:      # the floor south: the ledge along the cell's foot, its gold line down
                paste(C, ledge_s[::-1].copy(), x0, y0 + P - ledge_s.shape[0])
            elif dy == -1:   # the floor north
                paste(C, ledge_s, x0, y0)
            elif dx == 1:    # the floor east
                paste(C, np.ascontiguousarray(np.rot90(ledge_s, -1)), x0 + P - ledge_s.shape[0], y0)
            else:            # the floor west
                paste(C, np.ascontiguousarray(np.rot90(ledge_s, 1)), x0, y0)

# the north arcade: the middle tier of five panels between six pillars, the instruments' niche in the middle; a tier
# lower either side with a niche; a tier lower again with a quatrefoil; the frieze of small arches at their foot, a
# ledge over them
def tier(left: float, right: float, foot: float, top: float, panels: list[np.ndarray]) -> None:
    n = len(panels)
    step = (right - left) / n
    pw = step - 0.42
    for i, p in enumerate(panels):
        img = size(p, pw * T, (foot - 0.45 - top - 0.35) * T)
        paste(C, img, *at(img, left + (i + 0.5) * step, foot - 0.45))
    fr = size(FRIEZE, FRIEZE.shape[1] * 0.45 * T / FRIEZE.shape[0], 0.45 * T)
    x = left
    while x < right:
        w = min(fr.shape[1], round((right - x) * P))
        paste(C, fr[:, :w].copy(), round(x * P), round((foot - 0.45) * P))
        x += fr.shape[1] / P
    cope = size(mid, (right - left) * T, 0.38 * T)
    paste(C, cope, round(left * P), round((top - 0.05) * P))
    pil = column(size(PILLAR, 0.45 * T, 0.45 * T * PILLAR.shape[0] / PILLAR.shape[1]), round((foot - top + 0.25) * P), cap=round(0.22 * 0.45 * P * PILLAR.shape[0] / PILLAR.shape[1]), base=round(0.2 * 0.45 * P * PILLAR.shape[0] / PILLAR.shape[1]))
    for i in range(n + 1):
        paste(C, pil, *at(pil, left + i * step, foot))


for s in (-1, 1):
    m = (lambda c: c) if s < 0 else (lambda c: 2 * MID - c)
    lo, hi = sorted((m(6.2), m(7.7)))
    tier(lo, hi, 4.6, 2.5, [PANEL_Q])
    lo, hi = sorted((m(7.7), m(9.9)))
    tier(lo, hi, 4.15, 1.45, [PANEL_N])
tier(9.9, 20.1, 4.1, 0.4, [PANEL_Q, PANEL_Q, PANEL_N, PANEL_Q, PANEL_Q])
# the niches of the west and east walls
for cx in (3.15, 26.85):
    img = size(PANEL_N, 1.15 * T, 1.15 * T * PANEL_N.shape[0] / PANEL_N.shape[1])
    paste(C, img, *at(img, cx, 12.75))

# the channels, from their lands into the bier's sides: the red and the dust along the floor's upper row (6), turning
# down into the bier; the white and the black along its lower row (8), turning up into it; the thorns straight down
# through it from the north
def run(colour: str, x0: float, x1: float, yc: float, turn: str) -> None:
    """A channel straight from x0 toward x1 (cells) along yc, turning at x1 `up` or `down` into the bier."""
    across = channel(colour, 'across')
    a = size(across, across.shape[1] * CW * T / across.shape[0], CW * T)
    t = channel(colour, 'turn')
    tw = CW * T * t.shape[1] / (t.shape[0] * 0.49)
    turned = size(t, tw, CW * T / 0.49)
    # (the sheet's turn comes from the west and goes up; flipped as each needs)
    east = x1 > x0
    if not east:
        turned = turned[:, ::-1]
    if turn == 'down':
        turned = turned[::-1]
    turned = np.ascontiguousarray(turned)
    lo, hi = sorted((x0, x1))
    straight_to = (x1 - turned.shape[1] / P) if east else (x1 + turned.shape[1] / P)
    s0, s1 = sorted((x0, straight_to))
    x = s0
    while x < s1:
        w = min(a.shape[1], round((s1 - x) * P) + 1)
        paste(C, a[:, :w].copy(), round(x * P), round((yc - CW / 2) * P))
        x += a.shape[1] / P - 0.02
    tx = round(straight_to * P) if east else round(straight_to * P) - turned.shape[1]
    ty = round((yc - CW / 2) * P) if turn == 'down' else round((yc + CW / 2) * P) - turned.shape[0]
    paste(C, turned, tx, ty)


run('red', 5.15, 12.85, 6.35, 'down')
run('white', 3.95, 12.85, 8.25, 'up')
run('dust', 24.85, 17.15, 6.35, 'down')
run('black', 26.05, 17.15, 8.25, 'up')
th = size(THORNS, CW * T, CW * T * THORNS.shape[0] / THORNS.shape[1])
for y0, y1 in ((4.0, 5.9), (8.4, 10.0)):
    piece = th[:round((y1 - y0) * P)]
    paste(C, np.ascontiguousarray(piece), round((MID - CW / 2) * P), round(y0 * P))

# the step down from the bier's floor, either side of the bier, its gold line down to the floor below
for x0, x1 in ((4.0, 13.0), (17.0, 26.0)):
    step = size(mid, (x1 - x0) * T, LT * T)[::-1]
    paste(C, np.ascontiguousarray(step), round(x0 * P), round(8.62 * P))

# the medallion of the Five in the middle of the floor; the spandrels in its corners; the diamonds on the walls and at
# the floor's foot
paste(C, MEDAL, *at(MEDAL, MID, 18.05 + MEDAL.shape[0] / P / 2))
for img, x, y in ((SPANDREL, 5.0, 9.15), (SPANDREL[:, ::-1], 25.0 - SPANDREL.shape[1] / P, 9.15),
                  (SPANDREL[::-1], 6.3, 22.9 - SPANDREL.shape[0] / P), (SPANDREL[::-1, ::-1], 23.7 - SPANDREL.shape[1] / P, 22.9 - SPANDREL.shape[0] / P)):
    paste(C, np.ascontiguousarray(img), round(x * P), round(y * P))
for cx, cy in ((3.25, 15.3), (26.75, 15.3), (MID, 25.85)):
    paste(C, DIAMOND, round(cx * P - DIAMOND.shape[1] / 2), round(cy * P - DIAMOND.shape[0] / 2))

Image.fromarray(C).save(LSW / CRYPT_OUT, optimize=True)
print('→', LSW / CRYPT_OUT)

# ------------------------------------------------------------------------------------------------ the things
cell = lambda c: round(c * P)
PIECES = {
    # the bier (three cells wide, its cell the middle one): its middle the crypt's, its foot half a cell up its row
    'bier': (BIER, BIER.shape[1] / 2 - cell(0.5), BIER.shape[0] + cell(0.5)),
    'nothing': (np.zeros((4, 4, 4), np.uint8), 2, 4),
}
width = sum(p.shape[1] + 4 for p, _, _ in PIECES.values())
height = max(p.shape[0] for p, _, _ in PIECES.values())
sheet_ = np.zeros((height, width, 4), np.uint8)
pieces, x = {}, 0
for name, (img, ax, ay) in PIECES.items():
    sheet_[:img.shape[0], x:x + img.shape[1]] = img
    pieces[name] = {'x': x, 'y': 0, 'w': img.shape[1], 'h': img.shape[0], 'ax': round(float(ax), 1), 'ay': round(float(ay), 1)}
    x += img.shape[1] + 4
Image.fromarray(sheet_).save(LSW / PIECES_OUT, optimize=True)
print('→', LSW / PIECES_OUT)

INDEX.write_text(json.dumps({
    'img': f'lsw/{PIECES_OUT}',
    'scale': 1 / K,
    'pieces': pieces,
    'crypt': {'img': f'lsw/{CRYPT_OUT}', 'w': W, 'd': H, 'doors': [], 'ground': True, 'pixelsPerTile': P,
              'slices': [{'row': H - 1, 'col': 0, 'tw': W, 'th': H, 'x': 0, 'y': 0, 'grid': ['.' * W] * H}]},
}, indent=1) + '\n')
print('→', INDEX)
