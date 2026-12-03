"""design-sense 후보 견본 — 판에 들어갈 진짜 글자를 후보 폰트마다 찍어 나란히 본다.

  python3 fontsheet.py -o 견본.jpg --text "망원동 빵집 오븐달|38,400개 1년|1년 동안 매일 와 줘서 고맙습니다" a.ttf b.otf …

옵션
  --text "줄1|줄2|…"        찍을 글자(| 로 줄 나눔 · 첫 줄이 가장 크게)
  --size 120              첫 줄 크기(나머지 줄은 0.55배)
  --bg #F6EBDD --fg #3A2219   바탕 · 글자 색 (판에 쓸 색으로)
  --label 라벨폰트.ttf       이름 적을 폰트(없으면 첫 후보)

빠진 글자(폰트에 없는 글자)가 있으면 이름 옆에 ⚠ 로 적는다 — 그 후보는 뺀다.
보는 순서: 그대로 읽히는가 → 목소리 → 무게 (결은 그다음).
"""
import sys as _s
if len(_s.argv) < 2 or _s.argv[1] in ('-h', '--help'): _s.exit(__doc__)
import sys, os
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

def opt(n, d=None):
    a = sys.argv
    return a[a.index(n) + 1] if n in a and a.index(n) + 1 < len(a) else d
FL = {'-o', '--text', '--size', '--bg', '--fg', '--label'}
fonts = []; skip = False
for x in sys.argv[1:]:
    if skip: skip = False; continue
    if x in FL: skip = True; continue
    fonts.append(x)
if not fonts: sys.exit(__doc__)
lines = (opt('--text') or '균형 위에 디자인을|한글 Abc 123').split('|')
S = int(opt('--size', 120)); BG = opt('--bg', '#F4F1EC'); FG = opt('--fg', '#222222')
LF = ImageFont.truetype(opt('--label') or fonts[0], 26)

def name_of(p):
    try:
        t = TTFont(p, lazy=True); n = t['name']
        return (n.getDebugName(16) or n.getDebugName(1) or os.path.basename(p)) + ' ' + (n.getDebugName(17) or n.getDebugName(2) or '')
    except Exception: return os.path.basename(p)
def missing(p, s):
    try: cm = TTFont(p, lazy=True).getBestCmap()
    except Exception: return []
    return sorted({c for c in s if not c.isspace() and ord(c) not in cm})

rows = []
for f in fonts:
    fts = [ImageFont.truetype(f, S if i == 0 else int(S * 0.55)) for i in range(len(lines))]
    hs = [ft.getbbox(l)[3] - ft.getbbox(l)[1] + int(ft.size * 0.45) for ft, l in zip(fts, lines)]
    ws = [ft.getlength(l) for ft, l in zip(fts, lines)]
    rows.append((f, fts, hs, ws, missing(f, ''.join(lines))))
W = int(max(max(r[3]) for r in rows)) + 120
H = sum(sum(r[2]) + 70 for r in rows) + 20
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im); y = 10
for f, fts, hs, ws, miss in rows:
    lab = name_of(f) + (f'   ⚠ 빠진 글자: {"".join(miss)}' if miss else '')
    d.text((40, y + 10), lab, font=LF, fill='#B3261E' if miss else '#8A7F74'); y += 52
    for ft, l, h in zip(fts, lines, hs):
        d.text((40, y), l, font=ft, fill=FG); y += h
    y += 18; d.line([20, y - 8, W - 20, y - 8], fill='#00000018' if False else '#D9D2C7', width=1)
im.save(opt('-o', '견본.jpg'), quality=90); print('견본:', opt('-o', '견본.jpg'), '·', len(rows), '개')
