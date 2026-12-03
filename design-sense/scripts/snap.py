"""보이는 글자 끝 맞추기 — html 판의 [data-id] 요소를 화면에 찍힌 글자(보이는 끝) 기준으로 선 · 이웃에 붙인다.
design-sense 는 판을 만들지 않는다 — 이 도구는 html 판을 만드는 스킬(호스트)이 빌려 쓰는 맞춤 도구다.
CSS 상자로 맞추면 폰트마다 다른 위 · 옆 여백 때문에 선이 어긋난다 → 보이는 끝으로 맞춘다.

  python3 snap.py 판.html … [--viewport 1080x1350]

요소에 다는 값 (data-…)
  l=72          보이는 왼끝을 72 에
  r=1008        보이는 오른끝을 1008 에 (l 과 함께 주면 글자 크기를 바꿔 폭을 맞춘다 — 끝까지 키우는 데 쓰지 않는다)
  ra=1008       보이는 오른끝을 1008 에 (크기 그대로 · 오른쪽 맞춤)
  lf=72         아래 12% 의 왼끝을 72 에 (광학 맞춤 — 1 의 발 · 받침 끝처럼 눈이 기대는 자리)
  la=<id>,<gap> <id> 의 오른끝 + gap 에 왼끝을
  t=140         보이는 위끝을 140 에
  after=<id>,<gap>  <id> 의 아래끝 + gap 에 위끝을
  bw=<id>       아래끝을 <id> 의 아래끝과 같게
여러 번(최대 16) 돌려 맞춘 html 을 같은 파일에 덮어쓰고, 같은 이름 png 를 찍고, 보이는 상자 표를 돌려준다.
"""
import sys as _s
if len(_s.argv) < 2 or _s.argv[1] in ('-h', '--help'): _s.exit(__doc__)
import sys, json, pathlib, io
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
import os
VW, VH = int(os.environ.get('SNAP_W', 1080)), int(os.environ.get('SNAP_H', 1350))

JS_LIST = """() => [...document.querySelectorAll('[data-id]')].map(e => {
  const r = e.getBoundingClientRect();
  return {id: e.dataset.id, x: r.left, y: r.top, w: r.width, h: r.height,
          l: e.dataset.l, lf: e.dataset.lf, r: e.dataset.r, ra: e.dataset.ra, t: e.dataset.t, after: e.dataset.after, bw: e.dataset.bw, la: e.dataset.la,
          left: parseFloat(e.style.left), top: parseFloat(e.style.top), fs: parseFloat(getComputedStyle(e).fontSize)};
})"""

def ink_box(img, d, pad=40):
    W, H = img.shape[1], img.shape[0]
    x0, y0 = max(0, int(d['x']) - pad), max(0, int(d['y']) - pad)
    x1, y1 = min(W, int(d['x'] + d['w']) + pad), min(H, int(d['y'] + d['h']) + pad)
    return x0, y0, x1, y1

def measure(pg, ids):
    """요소마다 그 요소만 보이게 찍어 잉크 상자를 잰다."""
    out = {}
    for d in ids:
        pg.evaluate("""(id) => { for (const e of document.querySelectorAll('section *')) e.style.visibility='hidden';
            const t = document.querySelector('[data-id="'+id+'"]'); t.style.visibility='visible'; t.querySelectorAll('*').forEach(c => c.style.visibility='visible'); t.dataset.oc = t.style.color; t.style.color='#000';
            const s=document.querySelector('section'); if (s.dataset.obg === undefined) s.dataset.obg = s.style.background; s.style.background='#FFFFFF'; }""", d['id'])
        a = np.asarray(Image.open(io.BytesIO(pg.screenshot())).convert('L'), dtype=float)
        pg.evaluate("""() => { for (const e of document.querySelectorAll('section *')) { e.style.visibility=''; if (e.dataset.oc !== undefined) { e.style.color = e.dataset.oc; delete e.dataset.oc; } }
            const s=document.querySelector('section'); s.style.background = s.dataset.obg; delete s.dataset.obg; }""")
        ys, xs = np.where(a < 200)
        if not len(xs): out[d['id']] = None; continue
        y0, y1 = ys.min(), ys.max(); band = ys >= y1 - (y1 - y0) * 0.12
        out[d['id']] = (int(xs.min()), int(y0), int(xs.max()) + 1, int(y1) + 1, int(xs[band].min()))
    return out

def run(path, rounds=16):
    p = pathlib.Path(path).resolve()
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': VW, 'height': VH})
        for _ in range(rounds):
            pg.goto(p.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
            L = pg.evaluate(JS_LIST); ink = measure(pg, L); moved = 0
            byid = {d['id']: d for d in L}
            for d in L:
                bx = ink[d['id']]
                if not bx: continue
                l, t, r, btm, lfoot = bx; dx = dy = 0; fs = d['fs']
                if d['l'] and d['r']:
                    want = float(d['r']) - float(d['l']); have = r - l
                    if abs(want - have) > 1: fs = fs * want / have
                if d['la']:
                    ref, gap = d['la'].split(','); rb = ink.get(ref)
                    if rb: dx = rb[2] + float(gap) - l
                elif d['lf']: dx = float(d['lf']) - lfoot
                elif d['l']: dx = float(d['l']) - l
                elif d['ra']: dx = float(d['ra']) - r
                if d['bw']:
                    rb = ink.get(d['bw'])
                    if rb: dy = rb[3] - btm
                elif d['t']: dy = float(d['t']) - t
                elif d['after']:
                    ref, gap = d['after'].split(','); rb = ink.get(ref)
                    if rb: dy = rb[3] + float(gap) - t
                if abs(dx) > 0.5 or abs(dy) > 0.5 or abs(fs - d['fs']) > 0.5:
                    moved += 1
                    pg.evaluate("""([id, L, T, F]) => { const e = document.querySelector('[data-id="'+id+'"]');
                        e.style.left = L + 'px'; e.style.top = T + 'px'; e.style.fontSize = F + 'px'; }""",
                                [d['id'], round(d['left'] + dx, 1), round(d['top'] + dy, 1), round(fs, 1)])
            html = pg.evaluate("() => '<!doctype html>' + document.documentElement.outerHTML")
            p.write_text(html, encoding='utf-8')
            if not moved: break
        pg.goto(p.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
        L = pg.evaluate(JS_LIST); ink = measure(pg, L)
        pg.screenshot(path=str(p.with_suffix('.png')))
        b.close()
    return ink

if __name__ == '__main__':
    a = sys.argv[1:]
    if '--viewport' in a:
        i = a.index('--viewport'); VW, VH = map(int, a[i + 1].split('x')); del a[i:i + 2]
    for f in a:
        ink = run(f)
        print('■', pathlib.Path(f).stem)
        for k, v in ink.items(): print(f'  {k:10s} 보이는 왼 {v[0]:4d} · 위 {v[1]:4d} · 오른 {v[2]:4d} · 아래 {v[3]:4d}' if v else f'  {k} 없음')
