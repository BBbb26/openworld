"""The candle library (2026-12-05): every candle, candlestick and candelabrum the game already has, on one sheet, each
under a number, so a new map takes its candles from here by number (the user's word: "以后我就只从这个蜡烛库里调用蜡烛").

Each entry is one design: its cold and lit pictures side by side where it has both, its west and east turns side by
side where it has two. All at the same scale (the packs' own, four pixels to the game's one), so their sizes compare; a
cell's ruler at the foot. Copies made smaller for one map (the Reliquary's, Beneath the Altar's) are not entries of
their own: they are noted under the design they were cut from.

    python3 games/openworld/tools/src/art/candle-library.py
      → tools/src/art/library/candles.png  (the sheet)
      → tools/src/art/library/candles.json (number → pack, pieces, where it is used)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ART = Path(__file__).resolve().parent
GAME = ART.parents[2]
OUT = ART / 'library'
FONT = '/usr/share/fonts/google-noto-cjk/NotoSansCJK-Medium.ttc'

# number: (name, pack, [pieces shown left to right], where it is used)
ENTRIES = [
    ('单支蜡烛·素', 'lights', ['candles_plain', 'candles_plain_lit'], '普通房间的蜡烛（默认）'),
    ('单支蜡烛·华丽', 'lights', ['candles_rich', 'candles_rich_lit'], '富人房间、至圣所'),
    ('小烛台', 'lights', ['candelabrum', 'candelabrum_lit'], '富人房间、至圣所（与上一款成套）'),
    ('木座三烛', 'firstlight-chapel', ['candles_cold', 'candles'], '初原村礼拜堂、修道院地下墓室、院长墓穴'),
    ('初曙蜡烛 A', 'first-dawn-chapel', ['candle_a'], '初曙礼拜堂'),
    ('初曙蜡烛 B', 'first-dawn-chapel', ['candle_b'], '初曙礼拜堂'),
    ('歇息礼拜堂烛台', 'rest-chapel', ['candelabrum'], '歇息礼拜堂'),
    ('鞭笞院烛台', 'scourge-chapel', ['candle'], '鞭笞院礼拜堂'),
    ('地下室烛台', 'scourge-undercroft', ['candelabrum'], '鞭笞院地下室'),
    ('公秤镇烛台', 'fairweight-chapel', ['candelabrum'], '公秤镇礼拜堂'),
    ('钉门村烛台', 'nailgate-chapel', ['candelabrum'], '钉门村礼拜堂'),
    ('白纱教堂烛台', 'whiteveil-church', ['candelabrum_w', 'candelabrum_e'], '白纱修道院教堂（左右两向）'),
    ('白纱小礼拜堂蜡烛', 'whiteveil-church', ['candles'], '白纱修道院教堂小礼拜堂'),
    ('至圣大殿三头高烛台', 'holyhall-nave', ['candelabrum_w', 'candelabrum_e'], '至圣大殿祭坛（左右两向）；圣髑室、坛下用的是它的缩小版'),
    ('至圣大殿侧廊烛台', 'holyhall-nave', ['candelabrum_aisle_w', 'candelabrum_aisle_e'], '至圣大殿侧廊（左右两向）'),
    ('至圣大殿正面高烛台', 'holyhall-nave', ['candelabrum_tall'], '日泉修道院'),
    ('金盘三烛', 'holyhall-nave', ['candles_w', 'candles_e'], '至圣大殿（左右两向）；圣髑室地上的蜡烛是它的缩小版'),
    ('日泉修道院烛台', 'sunwell-nave', ['candelabrum'], '日泉修道院中殿侧廊'),
]

CELL_W, COLS = 320, 6
BG, CARD, INK, DIM, GOLD = (24, 23, 28), (44, 42, 50), (236, 232, 222), (150, 146, 156), (226, 190, 120)
big, mid, small = (ImageFont.truetype(FONT, s, index=2) for s in (30, 17, 13))   # (index 2: the font's simplified Chinese face)


def pack(name: str) -> tuple[Image.Image, dict]:
    j = json.loads((GAME / f'client/src/{name}.json').read_text())
    return Image.open(GAME / 'public/assets' / j['img']).convert('RGBA'), j


# (every card as tall as the tallest picture needs: the pictures stand on one line, the words under it)
TALLEST = 0
for _, pk, pieces, _ in ENTRIES:
    _, j = pack(pk)
    TALLEST = max(TALLEST, *(j['pieces'][p]['h'] for p in pieces))
CELL_H = 84 + TALLEST + 120
rows = (len(ENTRIES) + COLS - 1) // COLS
sheet = Image.new('RGBA', (COLS * CELL_W + 40, rows * CELL_H + 150), BG)
d = ImageDraw.Draw(sheet)
d.text((24, 18), '蜡烛库', font=big, fill=INK)
d.text((150, 30), '编号 · 名称 · 素材包/图块 · 用在哪里；同一比例（游戏的 1 格 = 64 像素），冷/点亮、左/右两向并排', font=small, fill=DIM)
index = {}
for n, (name, pk, pieces, used) in enumerate(ENTRIES, 1):
    img, j = pack(pk)
    cx, cy = 20 + ((n - 1) % COLS) * CELL_W, 70 + ((n - 1) // COLS) * CELL_H
    d.rounded_rectangle((cx, cy, cx + CELL_W - 14, cy + CELL_H - 14), 10, fill=CARD)
    d.text((cx + 12, cy + 6), f'#{n:02d}', font=big, fill=GOLD)
    d.text((cx + 12, cy + 46), name, font=mid, fill=INK)
    # the pictures, standing on one line, side by side
    crops = []
    for p in pieces:
        r = j['pieces'][p]
        crops.append(img.crop((r['x'], r['y'], r['x'] + r['w'], r['y'] + r['h'])))
    floor_y = cy + 84 + TALLEST
    total = sum(c.width for c in crops) + 16 * (len(crops) - 1)
    x = cx + (CELL_W - 14 - total) // 2
    for c in crops:
        sheet.alpha_composite(c, (x, floor_y - c.height))
        x += c.width + 16
    d.line((cx + 20, floor_y + 1, cx + CELL_W - 34, floor_y + 1), fill=(70, 68, 78), width=1)
    # (its source and where it is used, each wrapped at the card's width)
    ly = floor_y + 10
    for words, colour in ((f'{pk} · {" / ".join(pieces)}', DIM), (used, INK)):
        line = ''
        for ch in words:
            if d.textlength(line + ch, font=small) > CELL_W - 40:
                d.text((cx + 12, ly), line, font=small, fill=colour)
                line, ly = '', ly + 18
            line += ch
        d.text((cx + 12, ly), line, font=small, fill=colour)
        ly += 22
    h = max(c.height for c in crops) / 4
    index[f'{n:02d}'] = {'name': name, 'pack': f'client/src/{pk}.json', 'img': j['img'], 'pieces': pieces,
                         'height_px': round(h, 1), 'height_cells': round(h / 16, 2), 'used': used}
# the ruler: a cell of the game at the sheet's scale
ry = sheet.height - 50
d.rectangle((24, ry, 24 + 64, ry + 8), fill=GOLD)
d.text((100, ry - 6), '= 游戏里的 1 格', font=small, fill=DIM)

OUT.mkdir(exist_ok=True)
sheet.convert('RGB').save(OUT / 'candles.png', optimize=True)
(OUT / 'candles.json').write_text(json.dumps(index, ensure_ascii=False, indent=1) + '\n')
print('→', OUT / 'candles.png', sheet.size)
print('→', OUT / 'candles.json', len(index), 'entries')
