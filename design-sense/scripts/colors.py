"""design-sense 색 뽑기 — 그리드 · 참조 이미지에서 바탕 · 글자색 · 강조색.

  python3 colors.py 그리드.png [--n 8] [--accent 4] [-o 칩.png] [--pick x,y x,y …]

dominant = 면적이 큰 색(바탕 · 글자색 후보) · accent = 채도 · 밝기 높은 색만 따로 모은 것(면적이 작아도 잡힘)
--pick 로 눈으로 고른 자리의 색을 더 찍는다(작은 면적의 핵심색은 숫자에 안 잡힐 수 있다 — 9칸 그리드면 칸 하나를 크게 보고 찍기).
-o 를 주면 색 칩 그림을 만든다 — 판 색 계획과 나란히 놓고 본다.
"""
import sys as _s
if len(_s.argv) < 2 or _s.argv[1] in ('-h', '--help'): _s.exit(__doc__)
import sys, json, colorsys
from collections import Counter
from PIL import Image, ImageDraw
a = sys.argv
if len(a) < 2: sys.exit(__doc__)
def opt(n, d=None): return a[a.index(n) + 1] if n in a else d
path = a[1]; n = int(opt('--n', 8)); na = int(opt('--accent', 4))
hexs = lambda c: '#%02X%02X%02X' % tuple(c[:3])
src = Image.open(path).convert('RGB'); im = src.copy(); im.thumbnail((480, 480))
q = im.quantize(n, method=Image.Quantize.MEDIANCUT).convert('RGB'); tot = im.width * im.height
data = list(q.get_flattened_data()) if hasattr(q, 'get_flattened_data') else list(q.getdata())
dom = [(hexs(c), round(v / tot, 3)) for c, v in Counter(data).most_common(n)]
pix = list(im.get_flattened_data()) if hasattr(im, 'get_flattened_data') else list(im.getdata())
px = [p for p in pix if (lambda h, s, v: s > 0.45 and v > 0.45)(*colorsys.rgb_to_hsv(*(x / 255 for x in p)))]
acc = []
if px:
    sub = Image.new('RGB', (len(px), 1)); sub.putdata(px)
    qa = sub.quantize(na, method=Image.Quantize.MEDIANCUT).convert('RGB')
    qd = list(qa.get_flattened_data()) if hasattr(qa, 'get_flattened_data') else list(qa.getdata())
    acc = [(hexs(c), round(v / tot, 3)) for c, v in Counter(qd).most_common(na)]
picks = []
if '--pick' in a:
    for xy in a[a.index('--pick') + 1:]:
        if xy.startswith('-'): break
        x, y = (int(v) for v in xy.split(','))
        box = src.crop((max(0, x - 3), max(0, y - 3), x + 4, y + 4)).resize((1, 1), Image.Resampling.BOX)
        picks.append((xy, hexs(box.getpixel((0, 0)))))
print(json.dumps({'dominant': dom, 'accent': acc, 'picks': picks}, ensure_ascii=False, indent=1))
if opt('-o'):
    allc = [c for c, _ in dom] + [c for c, _ in acc] + [c for _, c in picks]
    S = 120; sw = Image.new('RGB', (S * len(allc), S + 34), 'white'); d = ImageDraw.Draw(sw)
    for i, c in enumerate(allc):
        d.rectangle([i * S, 0, i * S + S - 4, S], fill=c); d.text((i * S + 6, S + 8), c, fill='#222')
    sw.save(opt('-o')); print('칩:', opt('-o'), file=sys.stderr)
