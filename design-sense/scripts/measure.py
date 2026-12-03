"""design-sense 폰트 결 재기 — 200px 로 찍어 보이는 글자로 잰다.

  python3 measure.py a.ttf b.otf … [-o 결과.json]

값 (reference/fonts.md §1 칸 읽는 법)
  hangul_bot   한글이 영문 바탕선 밑으로 내려간 정도(em) — 0.12 이상 ⚠ 상자 아래 여백이 모자라 보임
  cap_ratio    영문 대문자 높이 / 한글 높이
  digit_ratio  숫자 높이 / 한글 높이
  digit_top_gap 한글 위끝 - 숫자 위끝(em) — 0.12 이상 ⚠ 숫자 낮음
  width        한글 한 자 폭(em) — 0.8 미만 좁음 · 0.94 이상 넓음
  frame        가 / 각 높이 — 0.93 이상 네모틀 · 0.8 미만 탈네모
  stem         ㅣ 두께(em) — 무게 (0.05 가늚 · 0.08 보통 · 0.12 굵음 · 0.16+ 아주 굵음)
  contrast     ㅣ 두께 / ㅡ 두께 — 1.5 이상 큼(명조 · 붓끝)
"""
import sys as _s
if len(_s.argv) < 2 or _s.argv[1] in ('-h', '--help'): _s.exit(__doc__)
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
PX = 200
def ink(font, s):
    im = Image.new('L', (PX * (len(s) + 2), PX * 3), 0); d = ImageDraw.Draw(im)
    d.text((PX // 2, PX), s, font=font, fill=255, anchor='ls')
    a = np.asarray(im) > 100; ys, xs = np.where(a)
    if not len(ys): return None
    return dict(top=PX - ys.min(), bot=ys.max() - PX, h=ys.max() - ys.min(), arr=a)
def stem(font, ch, axis):
    r = ink(font, ch)
    if not r: return None
    a = r['arr']; ys, xs = np.where(a)
    if axis == 'v': return int(a[(ys.min() + ys.max()) // 2].sum())
    return int(a[:, (xs.min() + xs.max()) // 2].sum())
fonts = [x for x in sys.argv[1:] if x != '-o' and (sys.argv.index(x) == 0 or sys.argv[sys.argv.index(x) - 1] != '-o')]
if not fonts: sys.exit(__doc__)
res = {}
for p in fonts:
    f = ImageFont.truetype(p, PX); tt = TTFont(p, lazy=True)
    nm = tt['name'].getDebugName(4) or os.path.basename(p)
    upm = tt['head'].unitsPerEm; cmap = tt.getBestCmap()
    adv = tt['hmtx'][cmap[0xAC00]][0] / upm if 0xAC00 in cmap else None
    H = ink(f, '한글나라'); L = ink(f, 'HABE'); D = ink(f, '0123'); g1 = ink(f, '가'); g2 = ink(f, '각')
    sv = stem(f, 'ㅣ', 'v'); sh = stem(f, 'ㅡ', 'h')
    res[nm] = dict(
        file=os.path.basename(p),
        hangul_bot=float(round(H["bot"] / PX, 3)) if H else None,
        cap_ratio=float(round(L["h"] / H["h"], 2)) if (H and L) else None,
        digit_ratio=float(round(D["h"] / H["h"], 2)) if (H and D) else None,
        digit_top_gap=float(round((H["top"] - D["top"]) / PX, 3)) if (H and D) else None,
        width=round(adv, 2) if adv else None,
        frame=float(round(g1["h"] / g2["h"], 2)) if (g1 and g2) else None,
        stem=round(sv / PX, 3) if sv else None,
        contrast=round(sv / sh, 2) if (sv and sh) else None)
    m = res[nm]; warn = []
    if (m['hangul_bot'] or 0) >= 0.12: warn.append('한글 아래 ⚠')
    if (m['digit_top_gap'] or 0) >= 0.12: warn.append('숫자 낮음 ⚠')
    print(nm, {k: v for k, v in m.items() if k != 'file'}, ' '.join(warn))
o = sys.argv[sys.argv.index('-o') + 1] if '-o' in sys.argv else None
if o: json.dump(res, open(o, 'w'), ensure_ascii=False, indent=1)
