"""The Warden's Sanctum (sanctum, hollow.ts buildSanctum), the barrow's bottom, from the user's sheet and mock-up
(2026-12-05): sanctum/sheet.png (the knight in stone, his niche, the column, the vow's tomb, the wall's run and its
corner, the kerbs, the candles, the garland and the branch of thorns, the ring of thorns), sanctum/ref.png. In the
crypts' series' manner (holiest.py): the user's pictures taken as painted at four pixels to the game's one
(crypt_cut.py), on their own transparent ground.

- The crypt (`sanctum_crypt`, Buildings/Sanctum.png, drawn as ground over the whole map), read from the map's own cells
  (public/world/maps/sanctum.json): black beyond the walls; the floor great flagstones; the walls the user's run —
  where the floor lies south of them their face of coursed stone two cells high on its plinth, the thorns carved in it,
  and everywhere round the floor the row of capstones; the floor's kerb along them; the knights in their niches in the
  side bays, the two columns by the way in, the arch of the stair, the ring of thorns cut in the floor's middle.
- The things (Fixtures/Sanctum.png, the theme `sanctum`): the vow's tomb (the altar's look). The candles are the
  library's #02 and the braziers the map's own, larger (client/src/catalog.ts).

    python3 games/openworld/tools/src/art/sanctum.py      (after the map is made: gen:world)
"""
from __future__ import annotations

import json

import numpy as np
from PIL import Image
from scipy import ndimage

from crypt_cut import ART, K, T, sheet
from crypt_kit import GAME, LSW, hsh, paste

OWN = sheet(ART / 'sanctum/sheet.png')
MAP = GAME / 'public/world/maps/sanctum.json'
INDEX = GAME / 'client/src/sanctum.json'
CRYPT_OUT = 'Buildings/Sanctum.png'
PIECES_OUT = 'Fixtures/Sanctum.png'
P = T * K                         # a cell, in the picture's pixels
U = P // 2                        # a capstone
W, H = 24, 18
MID = 12.0
FH = 2                            # a face's height (cells)


def raw(box: tuple[int, int, int, int]) -> np.ndarray:
    """A piece of the sheet as painted, cropped to what is seen (not yet sized)."""
    x0, y0, x1, y1 = box
    p = OWN[y0:y1, x0:x1].copy()
    ys, xs = np.nonzero(p[..., 3])
    return p[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def size(a: np.ndarray, w: float, h: float | None = None) -> np.ndarray:
    """A picture made w by h pixels of the crypt's (h kept to its shape if not given), its edge hard."""
    h = h if h is not None else w * a.shape[0] / a.shape[1]
    img = Image.fromarray(a).convert('RGBa').resize((max(1, round(w)), max(1, round(h))), Image.LANCZOS).convert('RGBA')
    out = np.array(img)
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
    return out


def at(img: np.ndarray, cx: float, foot: float) -> tuple[int, int]:
    """Where a picture goes (its top-left) for its middle at `cx` and its foot at `foot` (cells)."""
    return round(cx * P - img.shape[1] / 2), round(foot * P) - img.shape[0]


def tiled(tex: np.ndarray) -> np.ndarray:
    """A texture laid over the whole picture from its top-left."""
    return np.tile(tex, (H * P // tex.shape[0] + 1, W * P // tex.shape[1] + 1, 1))[:H * P, :W * P]


# ------------------------------------------------------------------------------------------------ the pieces
KNIGHT = raw((305, 8, 482, 307))
NICHE = raw((653, 8, 882, 307))
PILLAR = raw((1083, 24, 1200, 298))
TOMB = raw((236, 345, 552, 585))
RING = raw((1004, 758, 1282, 1018))
GARLAND = raw((237, 849, 553, 963))
BRANCH = raw((710, 775, 815, 1009))
# the wall's run: its capstones (each a block of its own), the coursed stone between its pilasters, its plinth
CAPS = [OWN[350:405, x0:x1] for x0, x1 in ((631, 689), (689, 750), (845, 902))]
BRICK = OWN[409:518, 684:852]
PLINTH = OWN[524:568, 640:895]
SK = P / BRICK.shape[0]           # the run as large as its coursed stone is a cell high

# ------------------------------------------------------------------------------------------------ the map's cells
rows = json.loads(MAP.read_text())['map']['rows']
floor = np.array([[c in 'F<' for c in r] for r in rows])
# (the columns stand on the floor; the knights' bays are stone, their niches in it)
for x in (9, 15):
    floor[5, x] = True
for x in (2, 3, 20, 21):
    for y in (8, 9, 10):
        floor[y, x] = False

up = lambda a: np.repeat(np.repeat(a, P, 0), P, 1)
floor_px = up(floor)
wall_px = ~floor_px
yy, xx = np.mgrid[0:H * P, 0:W * P]
C = np.zeros((H * P, W * P, 4), np.uint8)
C[..., 3] = 255                    # beyond the walls, black

# ------------------------------------------------------------------------------------------------ the floor
# great flagstones of the mock-up's warm grey: half-cell units joined into slabs one to three units long, each its own
# shade and mottle, a dark joint round it, its top and west edges lit, its foot shadowed; a crack across a few; moss
# in a few joints
BASE = np.array([104, 101, 88], float)
UW, UH = W * 2, H * 2
slab = -np.ones((UH, UW), int)
n = 0
for uy in range(UH):
    for ux in range(UW):
        if slab[uy, ux] >= 0:
            continue
        r = hsh(ux, uy, 900)
        w, h = (3, 2) if r < 0.22 else (2, 2) if r < 0.6 else (3, 1) if r < 0.72 else (2, 1) if r < 0.86 else (1, 2) if r < 0.95 else (1, 1)
        while w > 1 and (ux + w > UW or (slab[uy, ux:ux + w] >= 0).any()):
            w -= 1
        while h > 1 and (uy + h > UH or (slab[uy:uy + h, ux:ux + w] >= 0).any()):
            h -= 1
        slab[uy:uy + h, ux:ux + w] = n
        n += 1
sid = np.repeat(np.repeat(slab, U, 0), U, 1)
shade = np.array([0.94 + 0.1 * hsh(i, 3, 901) for i in range(n)])
warm = np.array([hsh(i, 5, 902) - 0.5 for i in range(n)])
rng = np.random.default_rng(7)
mottle = ndimage.gaussian_filter(rng.normal(0, 1, (H * P, W * P)), 3) * 9 + ndimage.gaussian_filter(rng.normal(0, 1, (H * P, W * P)), 0.7) * 3
fl = BASE[None, None] * shade[sid][..., None] + mottle[..., None]
fl[..., 0] += warm[sid] * 6
fl[..., 2] -= warm[sid] * 4
# (the joints: where the slab beside differs)
right = np.zeros_like(sid, bool); right[:, :-1] = sid[:, :-1] != sid[:, 1:]
below = np.zeros_like(sid, bool); below[:-1] = sid[:-1] != sid[1:]
joint = ndimage.binary_dilation(right | below, structure=np.ones((2, 2)))
lit = ndimage.binary_dilation(np.roll(right, 2, 1) | np.roll(below, 2, 0), structure=np.ones((1, 1))) & ~joint
dark = (np.roll(right, -1, 1) | np.roll(below, -1, 0)) & ~joint
fl[lit] += 10
fl[dark] -= 9
fl[joint] = [74, 72, 62]
# (a few cracks: a wandering dark line across a slab)
for i in range(n):
    if hsh(i, 7, 903) > 0.1:
        continue
    ys, xs = np.nonzero(slab == i)
    x, y = (xs.min() + hsh(i, 8, 904) * (xs.max() - xs.min() + 1)) * U, ys.min() * U + 3.0
    for _ in range((ys.max() - ys.min() + 1) * U - 6):
        x += (hsh(i, int(y), 905) - 0.5) * 1.6
        xi, yi = int(x), int(y)
        if 0 <= yi < H * P and 0 <= xi < W * P and sid[yi, xi] == i:
            fl[yi, xi] = fl[yi, xi] * 0.62
        y += 1
# (moss in some joints)
moss = joint & (ndimage.gaussian_filter(rng.normal(0, 1, (H * P, W * P)), 6) > 0.12)
fl[moss] = [72, 82, 52]
C[floor_px, :3] = fl[floor_px].clip(0, 255).astype(np.uint8)

# the kerb along the floor's edge: a step of stone a few pixels in, lit on its top, its edge inked, a second line
# inside it
near = ndimage.distance_transform_edt(floor_px)
step = floor_px & (near <= 10)
C[step, :3] = (np.array([122, 118, 101]) + mottle[step][:, None] * 0.6).clip(0, 255).astype(np.uint8)
C[floor_px & (near > 10) & (near <= 12), :3] = [58, 56, 48]
C[floor_px & (near > 12) & (near <= 13), :3] = [126, 122, 105]
C[floor_px & (near > 18) & (near <= 20), :3] = [80, 78, 67]
C[floor_px & (near > 20) & (near <= 21), :3] = [118, 114, 98]

# ------------------------------------------------------------------------------------------------ the walls
# the faces: wall up to two cells above the floor (the north walls, seen from the south), the user's coursed stone on
# his plinth
face = np.zeros_like(floor_px)
for k in range(1, FH * P + 1):
    face[:-k] |= floor_px[k:]
face &= wall_px
brick = size(BRICK, BRICK.shape[1] * SK, P)
bt = tiled(brick)
pl = size(PLINTH, PLINTH.shape[1] * SK, PLINTH.shape[0] * SK)
# (the plinth at each face's foot: the face's last rows above the floor)
foot = np.zeros_like(face)
for k in range(1, pl.shape[0] + 1):
    foot[:-k] |= floor_px[k:]
foot &= face
plinth_row = np.zeros(face.shape, int)       # (how far up the plinth each pixel is)
for k in range(1, pl.shape[0] + 1):
    m_ = np.zeros_like(face); m_[:-k] = floor_px[k:]
    plinth_row[m_ & (plinth_row == 0)] = k
fc = bt[..., :3].astype(float)
# (deeper toward its top, under the capstones)
depth = np.zeros(face.shape)
for k in range(1, FH * P + 1):
    m_ = np.zeros_like(face); m_[:-k] = floor_px[k:]
    depth[m_ & (depth == 0)] = k
fc *= (1.0 - 0.16 * (depth / (FH * P)))[..., None]
C[face, :3] = fc[face].clip(0, 255).astype(np.uint8)
for k in range(1, pl.shape[0] + 1):
    sel = foot & (plinth_row == k)
    C[sel, :3] = pl[pl.shape[0] - k][xx[sel] % pl.shape[1], :3]

# the capstones: every half-cell of wall next to the floor or a face (round the corners too), a block of the user's
# each, the blocks in turn
cap = ndimage.maximum_filter(floor_px | face, size=2 * U + 1) & wall_px & ~face
blocks = [size(c, U, U) for c in CAPS]
for by in range(H * 2):
    for bx in range(W * 2):
        if cap[by * U + U // 2, bx * U + U // 2]:
            b = blocks[int(hsh(bx, by, 910) * len(blocks))]
            C[by * U:(by + 1) * U, bx * U:(bx + 1) * U] = b
            C[by * U:(by + 1) * U, bx * U:(bx + 1) * U, 3] = 255
# (an ink line where a face meets the black or a capstone above it)
edge = face & ndimage.binary_dilation(~face & ~floor_px, iterations=2)
C[edge, :3] = [34, 33, 30]

# the thorns carved in the north faces either side of the stair, mirrored about the stair's middle (12.5, not the
# hall's): a garland over a panel, a branch on the face either side of the way in, in its cell and above its plinth
WAY = 12.5
for s in (-1, 1):
    mx = (lambda c: c) if s < 0 else (lambda c: 2 * WAY - c)
    g = size(GARLAND, 1.15 * P)
    g = g if s < 0 else g[:, ::-1]
    paste(C, np.ascontiguousarray(g), *at(g, mx(8.0), 3.75))
    b = size(BRANCH, 0.55 * P)
    b = b if s < 0 else b[:, ::-1]
    paste(C, np.ascontiguousarray(b), *at(b, mx(10.5), 5.0 - (pl.shape[0] + 4) / P))

# ------------------------------------------------------------------------------------------------ what stands in it
# the ring of thorns cut in the middle of the floor, its corners marked
ring = size(RING, 4.6 * P)
ring[..., 3] = (ring[..., 3] * 0.9).astype(np.uint8)
x0, y0 = round(MID * P - ring.shape[1] / 2), round(8.85 * P - ring.shape[0] / 2)
sub = C[y0:y0 + ring.shape[0], x0:x0 + ring.shape[1]]
al = ring[..., 3:4] / 255.0
sub[..., :3] = (sub[..., :3] * (1 - al) + ring[..., :3] * al).astype(np.uint8)

# the columns by the way in
pil = size(PILLAR, 0.95 * P)
for cx in (9.5, 15.5):
    paste(C, pil, *at(pil, cx, 5.92))

# the knights in their niches in the side bays, his shield on his left in both
niche = size(NICHE, 2.3 * P)
knight = size(KNIGHT, 2.6 * P * KNIGHT.shape[1] / KNIGHT.shape[0], 2.6 * P)
for cx in (3.0, 21.0):
    paste(C, niche, *at(niche, cx + (0.1 if cx < MID else -0.1), 11.02))
    paste(C, knight, *at(knight, cx + (0.12 if cx < MID else -0.08), 10.9))

# the arch over the stair up, the day's light in it from the ossuary above
arch = size(NICHE, 1.75 * P)
inside = ndimage.binary_fill_holes(arch[..., 3] > 0) & (arch[..., :3].astype(int).sum(-1) < 250)
inside = ndimage.binary_opening(inside, iterations=2)
ys, xs = np.nonzero(inside)
t = ((np.arange(arch.shape[0]) - ys.min()) / max(1, ys.max() - ys.min())).clip(0, 1)
light = np.array([248, 240, 214])[None] * (1 - t[:, None]) + np.array([196, 186, 160])[None] * t[:, None]
arch[inside, :3] = light[np.nonzero(inside)[0]].astype(np.uint8)
paste(C, arch, *at(arch, 12.5, 2.02))

Image.fromarray(C).save(LSW / CRYPT_OUT, optimize=True)
print('→', LSW / CRYPT_OUT)

# ------------------------------------------------------------------------------------------------ the things
tomb = size(TOMB, 3.0 * P)
PIECES = {
    # the vow's tomb, three cells across, its cell the middle one; its foot a little below its row's
    'tomb': (tomb, tomb.shape[1] / 2, tomb.shape[0] - round(0.3 * P)),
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
