"""design-sense 균형 점검 — 화면에 찍힌 글자(보이는 글자 끝)로 잰다 (v0.2.1)
  잉크 = 화면에 실제로 찍힌 글자 · 그림 픽셀(CSS 상자가 아니라 보이는 끝)

  python3 check.py 판1.html 판2.html … [옵션]
  python3 check.py 장면.png …                      (그림이면 무게중심만)

옵션
  --safe shorts | none | 위,아래,왼,오른          안전 영역(기본 none · shorts = 300,480,60,200)
  --viewport 1080x1920                          판 크기(없으면 html 첫 'width: Npx; height: Npx' · 그다음 1920x1080)
  --rewrite /_font/=./fonts                     html 안 경로 앞부분을 로컬 폴더로 바꿔 찍기(여러 번 가능)
  --map map.json                                /_blob/<키> 같은 경로를 파일로 바꾸는 표 {"키": "파일"} (캔버스 판)
  --zoom 폴더                                    걸린 자리만 1:1로 잘라 저장(<판>_걸림N.png · 빨간 상자) — 걸린 것이 없으면 만들지 않는다
  --zoom-all                                    (--zoom 과 함께) 판 전체를 480px 띠로 잘라 저장(<판>_N.png · 꼼꼼한 길)
  --png 폴더                                     판을 그대로 png 로 저장(<판>.png · 유저에게 넘길 완성본)
  --md 기록.md                                   점검 표를 마크다운으로 덧붙여 쓴다(design-sense_기록.md 에 바로)
  --sheet 모음.jpg                               형제 판을 한 장에 모아 무게중심 표적과 함께 저장(한눈 비교용 · 판정용 아님)
  --json 결과.json                               잰 값 저장
  --at 360,168                                  쓰이는 크기로 줄여 보기 — 판 폭을 이 너비들로 줄여 밝은 · 어두운 바탕에 나란히(<판>_작게.png · --zoom 폴더 또는 지금 폴더)
                                                썸네일 · 목록 · 피드처럼 작게 보이는 자리에서 쓴다 · 판정은 눈으로

재는 것 (balance.md 5층 표)
  무게   판 뿌리 색(없으면 가장자리 최빈색)을 바탕으로 차이 70 넘는 픽셀의 무게중심 — 값만 적는다(걸린 것에 세지 않음 · 쏠려 보일 때만 눈으로)
  안전   보이는 글자가 안전 영역 밖
  상자   글자가 앉은 상자(탭 · 칩 · 이름표 · 쪽지 · 카드 · 글자 뒤에 깔린 띠) 안 보이는 글자만(다른 요소 숨기고 · 기울기만 풀고 · 가운데 맞춤 이동은 그대로)
         한 줄짜리 상자는 위 = 아래 ±2 · 모든 상자 여백 = 위아래 ≥ max(6, 글자 × 0.3) · 옆 ≥ max(8, 글자 × 0.5) — 한글은 네모를 꽉 채워 같은 여백도 좁아 보인다
  붙음   위아래 보이는 글자 간격 < max(8, 작은 글자 × 0.15) · 같은 크기 줄끼리는 < max(6, 글자 × 0.10) · 겹치면 겹침
  밑줄   얇은 막대(높이 ≤ 16 · 폭 ≥ 높이 × 3)의 양끝이 위 낱말 양끝과 8px 넘게 다름 · 위 글자와 6~24px 밖 · 아래 글자와 < max(12, 아래 글자 × 0.2)
         (기울기 뺀 제 크기로 가림 · 부모 폭 60% 넘는 칸 나눔 줄 · 공책 줄은 글자에 닿는지만)
  축     큰 글자(≥ 40px) · 큰 상자 왼끝끼리 3~24px 차이(목업 안쪽은 뺌)
  띄어   56px 이상 글자의 낱말 사이 > 글자 크기 × 0.42
  닿음   작은 장식 · 그림이 보이는 글자나 글자 있는 상자에 반쯤 걸침
  형제   무게중심이 판들 가운데값에서 0.08 넘게 떨어진 판
숫자는 일부만 잰다 — 모음 · 작게 본 판을 보고, 걸린 자리는 확대 조각으로 본다(balance.md).
"""
import sys, re, os, json, pathlib, statistics
import numpy as np
from PIL import Image, ImageDraw

if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'): sys.exit(__doc__)

def opt(name, default=None, many=False):
    a = sys.argv; vals = []
    for i, x in enumerate(a):
        if x == name and i + 1 < len(a): vals.append(a[i + 1])
    return vals if many else (vals[-1] if vals else default)

FLAGS = {'--safe', '--viewport', '--rewrite', '--map', '--sheet', '--json', '--zoom', '--at', '--png', '--md'}
BOOL = {'--zoom-all'}
files = []; skip = False
for x in sys.argv[1:]:
    if skip: skip = False; continue
    if x in FLAGS: skip = True; continue
    if x in BOOL: continue
    files.append(x)
if not files: sys.exit(__doc__)

SAFE = opt('--safe', 'none')
PRESET = {'none': None, 'shorts': (300, 480, 60, 200)}
SAFE = PRESET[SAFE] if SAFE in PRESET else tuple(int(v) for v in SAFE.split(','))
REW = [r.split('=', 1) for r in opt('--rewrite', many=True)]
MAP = json.load(open(opt('--map'))) if opt('--map') else {}
ZOOM = opt('--zoom')
if ZOOM: os.makedirs(ZOOM, exist_ok=True)

def prep(path):
    h = open(path, encoding='utf-8').read()
    h = re.sub(r'<script[^>]*src="\./support\.js"[^>]*></script>', '', h)
    base = pathlib.Path(path).resolve().parent
    def to_uri(p):
        p = pathlib.Path(p); p = p if p.is_absolute() else (base / p)
        return p.resolve().as_uri()
    if MAP:
        h = re.sub(r'/_blob/([0-9a-zA-Z_\-]+)', lambda m: to_uri(MAP[m.group(1)]) if m.group(1) in MAP else m.group(0), h)
    for pre, d in REW:
        h = re.sub(re.escape(pre) + r'([^)\s"\']+)', lambda m: to_uri(os.path.join(d, m.group(1))), h)
    vp = opt('--viewport')
    if vp: w, hh = (int(v) for v in vp.lower().split('x'))
    else:
        m = re.search(r'width:\s*(\d+)px;\s*height:\s*(\d+)px', h)
        w, hh = (int(m.group(1)), int(m.group(2))) if m else (1920, 1080)
    tmp = base / f'_ds_check_{pathlib.Path(path).stem}.html'
    open(tmp, 'w', encoding='utf-8').write(h)
    return tmp, w, hh

def centroid(a, bg=None):
    if bg is None:
        edge = np.concatenate([a[:6].reshape(-1, 3), a[-6:].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
        vals, cnt = np.unique(edge, axis=0, return_counts=True); bg = vals[cnt.argmax()]
    w = np.abs(a - np.array(bg)).sum(-1).astype(float); w[w < 70] = 0
    if w.sum() == 0: return 0.5, 0.5, bg
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    return round((w * xx).sum() / w.sum() / a.shape[1], 3), round((w * yy).sum() / w.sum() / a.shape[0], 3), bg

# ---- 페이지에서 읽는 것 ----
TEXT_SEL = "[...document.querySelectorAll('body *:not(script):not(style)')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()))"
JS_ROOT = """([vw, vh]) => { for (const e of document.querySelectorAll('body *')) { const r = e.getBoundingClientRect();
  if (Math.abs(r.width - vw) < 2 && Math.abs(r.height - vh) < 2) { const cs = getComputedStyle(e); return [cs.backgroundColor, cs.backgroundImage]; } } return null }"""
JS_TEXT = "() => " + TEXT_SEL + """.map((e, i) => {
  const rg = document.createRange(); rg.selectNodeContents(e); const r = rg.getBoundingClientRect(); const cs = getComputedStyle(e);
  let rot = false; for (let p = e; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).transform !== 'none') rot = true;
  const words = [];
  for (const n of e.childNodes) { if (n.nodeType !== 3) continue; const t = n.textContent; const re = /\\S+/g; let m;
    while ((m = re.exec(t))) { const w = document.createRange(); w.setStart(n, m.index); w.setEnd(n, m.index + m[0].length); const b = w.getBoundingClientRect();
      words.push({w: m[0], l: b.left, t: b.top, r: b.right, b: b.bottom}); } }
  const all = """ + TEXT_SEL + """; let par = -1; for (let p = e.parentElement; p; p = p.parentElement) { const k = all.indexOf(p); if (k >= 0) { par = k; break; } }
  return {i, n: e.dataset.name || e.textContent.trim().slice(0, 12), fs: parseFloat(cs.fontSize), l: r.left, t: r.top, r: r.right, b: r.bottom, rot, words, par} })"""
JS_SHAPES = """(area) => { const out = {bars: [], decos: [], big: [], boxes: []};
  for (const e of document.querySelectorAll('body *:not(script):not(style)')) {
    const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue; const cs = getComputedStyle(e);
    if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0) continue;
    const hasText = e.textContent.trim().length > 0 && e.tagName.toLowerCase() !== 'svg';
    const bg = cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent' || cs.backgroundImage !== 'none';
    const bord = parseFloat(cs.borderTopWidth) > 0;
    const tag = e.tagName.toLowerCase(); const nm = e.dataset.name || tag;
    let rot = false; for (let p = e; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).transform !== 'none') rot = true;
    const pr = e.parentElement; const root = pr && Math.abs(pr.getBoundingClientRect().width - innerWidth) < 2 && Math.abs(pr.getBoundingClientRect().height - innerHeight) < 2;
    if (pr && !root && !pr.dataset.dsg) pr.dataset.dsg = String(Math.random()).slice(2, 9);
    const o = {n: nm, l: r.left, t: r.top, r: r.right, b: r.bottom, rot, g: (pr && !root) ? pr.dataset.dsg : null, bg: cs.backgroundColor};
    const ow = e.offsetWidth || r.width, oh = e.offsetHeight || r.height;   // 기울기 뺀 제 크기 — 기운 줄이 장식으로 잡히지 않게
    o.wide = !!(pr && pr.offsetWidth && ow >= 0.6 * pr.offsetWidth && !root);   // 카드 폭을 가로지르는 칸 나눔 줄 · 공책 줄 = 밑줄 아님
    if (e.closest('svg') && tag !== 'svg') continue;
    if (!hasText && tag !== 'img' && tag !== 'svg' && bg && oh <= 16 && ow >= 3 * oh && ow >= 40 && ow < innerWidth * 0.9) { out.bars.push(o); continue; }
    if (!hasText && (tag === 'svg' || tag === 'img' || bg) && r.width * r.height < area * 0.02 && r.width * r.height > 120) { out.decos.push(Object.assign(o, {img: tag === 'img'})); continue; }
    if (!hasText && tag === 'img') { out.decos.push(Object.assign(o, {img: true, large: true})); continue; }
    if ((bg || bord) && r.width >= 500 && r.width < innerWidth * 0.95) out.big.push(o);
    if (hasText && bg && r.width >= 200) out.boxes.push(o);
  } return out }"""
JS_BOXES = """() => { const vw = innerWidth, vh = innerHeight;
  const texts = """ + TEXT_SEL + """;
  const isBox = e => { if (!(e instanceof HTMLElement)) return false; const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
    if (r.width < 24 || r.height < 16 || r.width * r.height > 0.25 * vw * vh) return false;
    const bg = (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== 'transparent') || cs.backgroundImage !== 'none';
    return bg || parseFloat(cs.borderTopWidth) > 0 };
  // 글자마다 그 글자가 앉은 상자 = 글자 가운데 아래로 처음 만나는 상자 (자식 칩 · 뒤에 깔린 띠 · 탭 · 쪽지 모두)
  const own = new Map();
  texts.forEach(t => { const q = document.createRange(); q.selectNodeContents(t); const b = q.getBoundingClientRect(); if (!b.width) return;
    const st = document.elementsFromPoint(b.left + b.width / 2, b.top + b.height / 2);
    const box = st.find(x => (x === t || !t.contains(x)) && isBox(x)); if (!box) return;
    const r = box.getBoundingClientRect(); if (b.left < r.left - 1 || b.right > r.right + 1 || b.top < r.top - 1 || b.bottom > r.bottom + 1) return;
    if (!own.has(box)) own.set(box, []); own.get(box).push({t, lines: q.getClientRects().length}) });
  const out = []; let i = 0;
  for (const [e, ts] of own) { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); e.dataset.dsk = i;
    ts.forEach(x => x.t.dataset.dsk2 = (x.t.dataset.dsk2 || '') + ' ' + i);
    out.push({k: i, n: e.dataset.name || ts[0].t.textContent.trim().slice(0, 10) || e.tagName, x: r.x, y: r.y, w: r.width, h: r.height,
      bw: parseFloat(cs.borderTopWidth) || 0, rad: Math.min(parseFloat(cs.borderTopLeftRadius) || 0, r.height / 2),
      fs: Math.max(...ts.map(x => parseFloat(getComputedStyle(x.t).fontSize))), one: ts.length === 1 && ts[0].lines <= 1,
      noBottom: (parseFloat(cs.borderBottomWidth) || 0) === 0 && (parseFloat(cs.borderTopWidth) || 0) > 0}); i++; }
  return out }"""

def inter(a, b):  # (l,t,r,b)
    return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def contains(a, b, pad=2):
    return a[0] - pad <= b[0] and a[1] - pad <= b[1] and a[2] + pad >= b[2] and a[3] + pad >= b[3]

SHOT = None
def relations(T, S):
    """T: 글자(잉크 있음) · S: 막대 · 장식 · 큰 상자 · 글자 상자 — 관계값"""
    R = {'붙음': [], '밑줄': [], '축': [], '띄어': [], '닿음': []}
    ink = [t for t in T if t.get('ink')]
    cbig = [(b['l'], b['t'], b['r'], b['b']) for b in S['big'] if any(contains((b['l'], b['t'], b['r'], b['b']), t['ink']) for t in ink)]
    def same_mock(A, B): return any(contains(g, A) and contains(g, B) for g in cbig)   # 목업 안쪽 = 디자인 시스템 · 붙음에서 뺌
    # 붙음 · 겹침 — 바로 아래 이웃만
    for a in ink:
        A = a['ink']; best = None
        for b in ink:
            if b is a or b.get('par') == a['i'] or a.get('par') == b['i']: continue
            B = b['ink']
            ov = min(A[2], B[2]) - max(A[0], B[0])
            if ov <= 0.3 * min(A[2] - A[0], B[2] - B[0]) or B[1] <= A[1]: continue
            if best is None or B[1] < best['ink'][1]: best = b
        if best and not same_mock(A, best['ink']):
            B = best['ink']; gap = B[1] - A[3]
            same = abs(a['fs'] - best['fs']) <= 0.2 * max(a['fs'], best['fs'])   # 같은 덩어리 줄끼리는 줄 간격 기준
            lim = max(6, 0.10 * a['fs']) if same else max(8, 0.15 * min(a['fs'], best['fs']))
            if gap < 0 and inter(A, B) > 0: R['붙음'].append(dict(a=a['n'], b=best['n'], gap=int(gap), kind='겹침', box=[min(A[0], B[0]), A[1], max(A[2], B[2]), B[3]]))
            elif 0 <= gap < lim: R['붙음'].append(dict(a=a['n'], b=best['n'], gap=int(gap), kind='붙음', box=[min(A[0], B[0]), A[1], max(A[2], B[2]), B[3]]))
    # 밑줄 · 막대
    for bar in S['bars']:
        L = (bar['l'], bar['t'], bar['r'], bar['b']); up = None; dn = None
        if SHOT is not None:
            cx_ = int((L[0] + L[2]) / 2); my = int((L[1] + L[3]) / 2); H_, W_ = SHOT.shape[:2]
            if 0 <= cx_ < W_ and 3 <= L[1] and L[3] + 3 < H_:
                mid = SHOT[min(H_ - 1, my), cx_]; ab = SHOT[int(L[1]) - 3, cx_]; be = SHOT[int(L[3]) + 3, cx_]
                if np.abs(mid - ab).sum() < 40 or np.abs(mid - be).sum() < 40: continue   # 둘레와 같은 색 = 덮개 조각 · 밑줄 아님
        for t in ink:
            I = t['ink']
            if min(I[2], L[2]) - max(I[0], L[0]) <= 0: continue
            if I[3] <= L[1] + 4 and L[1] - I[3] < 48 and (up is None or I[3] > up['ink'][3]): up = t
            if I[1] >= L[3] - 2 and (dn is None or I[1] < dn['ink'][1]): dn = t
        msg = []
        if up:
            gap = L[1] - up['ink'][3]
            ws = [w for w in up['words'] if min(w['r'], L[2]) - max(w['l'], L[0]) > 0] or up['words']
            if ws:
                dl = L[0] - min(w['l'] for w in ws); dr = L[2] - max(w['r'] for w in ws)
                if abs(dl) > 8 or abs(dr) > 8: msg.append(f"양끝이 '{' '.join(w['w'] for w in ws)}' 과 왼 {dl:+.0f} · 오른 {dr:+.0f}")
            if gap < 6 or gap > 24: msg.append(f"위 '{up['n']}' 와 {gap:.0f}px")
        if dn and dn['ink'][1] - L[3] < max(12, 0.2 * dn['fs']): msg.append(f"아래 '{dn['n']}' 와 {dn['ink'][1] - L[3]:.0f}px")
        if bar.get('wide'):   # 칸 나눔 줄 — 낱말 폭 · 간격 기준 대신 글자에 닿는지만(기운 카드 안은 잴 수 없어 눈 칸으로)
            msg = [] if bar.get('rot') else [m for m in msg if m.startswith('아래') or (m.startswith('위') and up and L[1] - up['ink'][3] < 4)]
        if msg: R['밑줄'].append(dict(n=bar['n'], msg=' · '.join(msg), box=[int(v) for v in L]))
    # 축 — 목업(큰 상자) 안쪽은 뺌
    big = [(b['l'], b['t'], b['r'], b['b']) for b in S['big']]
    def inside(r, own=None): return any(contains(g, r) and g != own for g in big)
    cand = []
    for t in ink:
        if t['fs'] >= 40 and not t['rot'] and not inside(t['ink']): cand.append((t['ink'][0], t['n'], t['ink']))
    for b in S['boxes'] + S['big']:
        r = (b['l'], b['t'], b['r'], b['b'])
        if not b.get('rot') and not inside(r, r): cand.append((b['l'], b['n'], r))
    seen = set()
    for i, (x1, n1, r1) in enumerate(cand):
        for x2, n2, r2 in cand[i + 1:]:
            d = abs(x1 - x2)
            if 3 < d <= 24 and min(x1, x2) < 240 and (n1, n2) not in seen:
                seen.add((n1, n2)); R['축'].append(dict(a=n1, b=n2, xa=int(x1), xb=int(x2), box=[int(min(x1, x2)) - 4, int(min(r1[1], r2[1])), int(max(x1, x2)) + 4, int(max(r1[3], r2[3]))]))
    # 띄어쓰기
    for t in T:
        if t['fs'] < 56 or len(t['words']) < 2: continue
        gaps = [(b['l'] - a['r'], a['w'], b['w']) for a, b in zip(t['words'], t['words'][1:]) if abs(a['t'] - b['t']) < t['fs'] * 0.4]
        bad = [g for g in gaps if g[0] > 0.42 * t['fs']]
        if bad: R['띄어'].append(dict(n=t['n'], msg=', '.join(f"'{a}|{b}' {g:.0f}px({g / t['fs']:.2f})" for g, a, b in bad), box=[int(t['l']), int(t['t']), int(t['r']), int(t['b'])]))
    # 닿음 — 작은 장식 · 그림이 글자 · 글자 상자에 반쯤 걸침
    content_big = [b for b in S['big'] if any(contains((b['l'], b['t'], b['r'], b['b']), t['ink']) for t in ink)]   # 글자 든 카드 · 목업만(뒤판 · 색 면 빼고)
    tb = [(b['l'], b['t'], b['r'], b['b'], b['n'], b.get('g')) for b in S['boxes']] + [(b['l'], b['t'], b['r'], b['b'], b['n'] + '(테두리)', b.get('g')) for b in content_big]
    for d in S['decos']:
        D = (d['l'], d['t'], d['r'], d['b'])
        for t in ink:
            I = t['ink']
            if inter(D, I) > 0 and not contains(D, I) and not contains(I, D):
                R['닿음'].append(dict(a=d['n'], b=t['n'], box=[int(min(D[0], I[0])), int(min(D[1], I[1])), int(max(D[2], I[2])), int(max(D[3], I[3]))]))
        if d.get('large'): continue
        for B in tb:
            if d.get('g') and d.get('g') == B[5]: continue
            if inter(D, B[:4]) > 0 and not contains(D, B[:4]) and not contains(B[:4], D):
                R['닿음'].append(dict(a=d['n'], b=B[4], box=[int(min(D[0], B[0])), int(min(D[1], B[1])), int(max(D[2], B[2])), int(max(D[3], B[3]))]))
    return R

res, shots = {}, {}
html = [f for f in files if f.lower().endswith(('.html', '.htm'))]
if html:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        br = p.chromium.launch()
        for f in html:
            tmp, w, hh = prep(f)
            pg = br.new_page(viewport={'width': w, 'height': hh})
            pg.goto(tmp.as_uri()); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
            shot = f'/tmp/_ds_{pathlib.Path(f).stem}_w.png'; pg.screenshot(path=shot)
            base_a = np.asarray(Image.open(shot).convert('RGB')).astype(int)
            rootbg = pg.evaluate(JS_ROOT, [w, hh])
            T = pg.evaluate(JS_TEXT)
            for t in T:   # 글자만 지운 화면과 비교해 그 요소의 잉크만 잰다
                i = t['i']
                pg.evaluate(f"""() => {{ const e = {TEXT_SEL}[{i}]; e.dataset.dsOld = e.getAttribute('style') || '';
                    e.style.color = 'transparent'; e.style.textShadow = 'none'; e.style.webkitTextStroke = '0px';
                    e.querySelectorAll('*').forEach(c => {{ c.style.color = 'transparent'; c.style.textShadow = 'none'; c.style.webkitTextStroke = '0px' }}) }}""")
                pg.screenshot(path='/tmp/_ds_t.png')
                pg.evaluate(f"""() => {{ const e = {TEXT_SEL}[{i}]; e.setAttribute('style', e.dataset.dsOld);
                    e.querySelectorAll('*').forEach(c => {{ c.style.color = ''; c.style.textShadow = ''; c.style.webkitTextStroke = '' }}) }}""")
                d = np.abs(base_a - np.asarray(Image.open('/tmp/_ds_t.png').convert('RGB')).astype(int)).sum(-1) > 60
                m = np.zeros_like(d)
                y0, y1 = max(0, int(t['t']) - 60), min(hh, int(t['b']) + 60); x0, x1 = max(0, int(t['l']) - 60), min(w, int(t['r']) + 60)
                m[y0:y1, x0:x1] = d[y0:y1, x0:x1]
                rs = np.where(m.sum(1) >= 3)[0]; cs = np.where(m.sum(0) >= 3)[0]   # 모서리 흔들림(낱 픽셀)은 뺀다
                t['ink'] = [int(cs.min()), int(rs.min()), int(cs.max()), int(rs.max())] if len(rs) and len(cs) else None
            S = pg.evaluate(JS_SHAPES, w * hh)
            # 상자 — 기울기 풀고 · 다른 요소 숨기고
            pg.evaluate("""() => document.querySelectorAll('*').forEach(e => { const tr = getComputedStyle(e).transform; if (tr === 'none') return;
                const m = new DOMMatrix(tr); if (Math.abs(m.b) > 1e-3 || Math.abs(m.c) > 1e-3 || Math.abs(m.a - m.d) > 1e-3) e.style.transform = `translate(${m.e}px, ${m.f}px)` })""")   # 기울기 · 크기만 풀고 가운데 맞춤 이동은 남긴다
            boxes = pg.evaluate(JS_BOXES)
            pg.add_style_tag(content='body *:not([data-dsv]) { visibility: hidden !important } [data-dsv] { visibility: visible !important }')
            bx = []
            for o in boxes:
                pg.evaluate(f"""() => {{ const e = document.querySelector('[data-dsk="{o['k']}"]'); e.setAttribute('data-dsv', '');
                    document.querySelectorAll('[data-dsk2]').forEach(t => {{ if (t.dataset.dsk2.split(' ').includes('{o['k']}')) {{ t.setAttribute('data-dsv', ''); t.querySelectorAll('*').forEach(c => c.setAttribute('data-dsv', '')) }} }}) }}""")
                pg.screenshot(path='/tmp/_ds_b.png')
                pg.evaluate("() => document.querySelectorAll('[data-dsv]').forEach(c => c.removeAttribute('data-dsv'))")
                b = np.asarray(Image.open('/tmp/_ds_b.png').convert('RGB')).astype(int)
                ins = max(o['bw'] + 2, o['rad'] + 2)
                bb = 0 if o.get('noBottom') else o['bw']   # 아래 테두리 없는 탭 — 아래는 붙은 카드 윗선까지
                x0, y0, x1, y1 = o['x'] + ins, o['y'] + o['bw'] + 2, o['x'] + o['w'] - ins, o['y'] + o['h'] - max(bb, o['bw'] if o.get('noBottom') else 0) - 2
                r = b[int(y0):int(y1), int(x0):int(x1)]
                if r.size == 0: continue
                sb = b[int(o['y'] + o['h'] / 2), int(o['x'] + ins)]
                mm = np.abs(r - sb).sum(-1) > 150; ys = np.where(mm.sum(1) >= 2)[0]; xs = np.where(mm.sum(0) >= 2)[0]
                if len(ys) and len(xs):
                    pad = o['bw'] + 2
                    bx.append(dict(n=o['n'], fs=o['fs'], one=o['one'], top=int(ys.min()), bot=int((y1 - y0) - 1 - ys.max()),
                                   left=int(xs.min() + ins - pad), right=int((x1 - x0) - 1 - xs.max() + ins - pad),
                                   box=[int(o['x']), int(o['y']), int(o['x'] + o['w']), int(o['y'] + o['h'])]))
            pg.close(); os.remove(tmp)
            bg = None
            if rootbg and rootbg[1] == 'none' and rootbg[0] not in ('rgba(0, 0, 0, 0)', 'transparent'):
                bg = [int(v) for v in re.findall(r'\d+', rootbg[0])[:3]]
            cx, cy, bgv = centroid(base_a, bg)
            out = []
            if SAFE:
                Ts, Bs, Ls, Rs = SAFE
                for t in T:
                    ib = t.get('ink')
                    if ib and (ib[1] < Ts or ib[3] > hh - Bs or ib[0] < Ls or ib[2] > w - Rs): out.append(dict(n=t['n'], ink=ib))
            SHOT = base_a
            res[f] = dict(size=[w, hh], bg='#%02X%02X%02X' % tuple(int(v) for v in bgv), cx=cx, cy=cy, boxes=bx, safe_out=out, rel=relations(T, S))
            shots[f] = shot
        br.close()
for f in files:
    if f in res: continue
    a = np.asarray(Image.open(f).convert('RGB')).astype(int)
    cx, cy, bg = centroid(a)
    res[f] = dict(size=[a.shape[1], a.shape[0]], bg='#%02X%02X%02X' % tuple(int(v) for v in bg), cx=cx, cy=cy, boxes=[], safe_out=[], rel={})
    shots[f] = f

mx = statistics.median(r['cx'] for r in res.values()); my = statistics.median(r['cy'] for r in res.values())
for f, r in res.items():
    r['sibling_off'] = bool(len(res) > 2 and (abs(r['cx'] - mx) > 0.08 or abs(r['cy'] - my) > 0.08))

def tight(b):   # 상자 안 여백이 글자 크기에 비해 좁음
    return min(b['top'], b['bot']) < max(6, 0.3 * b['fs']) or min(b['left'], b['right']) < max(8, 0.5 * b['fs'])

total = 0
for f, r in res.items():
    st = pathlib.Path(f).stem
    wt = f"무게 {r['cx']} · {r['cy']}" + (' · 형제 판과 다름' if r['sibling_off'] else '')
    print(f"\n■ {st}  ({wt})")
    lines = []
    if SAFE: lines += [f"안전 밖  {o['n']} {o['ink']}" for o in r['safe_out']]
    lines += [f"상자    {b['n']} 위 {b['top']} / 아래 {b['bot']}" for b in r['boxes'] if b.get('one') and abs(b['top'] - b['bot']) > 2]
    lines += [f"여백    {b['n']} 위 {b['top']} · 아래 {b['bot']} · 왼 {b['left']} · 오른 {b['right']} (글자 {b['fs']:.0f}px · 위아래 {min(b['top'], b['bot']) / b['fs']:.2f} · 옆 {min(b['left'], b['right']) / b['fs']:.2f})"
              for b in r['boxes'] if tight(b)]
    rel = r.get('rel', {})
    lines += [f"{x['kind']}    {x['a']} ↔ {x['b']} {x['gap']}px" for x in rel.get('붙음', [])]
    lines += [f"밑줄    {x['n']}: {x['msg']}" for x in rel.get('밑줄', [])]
    lines += [f"축      {x['a']}({x['xa']}) ↔ {x['b']}({x['xb']})" for x in rel.get('축', [])]
    lines += [f"띄어    {x['n']}: {x['msg']}" for x in rel.get('띄어', [])]
    lines += [f"닿음    {x['a']} ↔ {x['b']}" for x in rel.get('닿음', [])]
    total += len(lines); r['lines'] = lines
    print('\n'.join('  ' + l for l in lines) if lines else '  걸린 것 없음')
print(f"\n걸린 것 {total}개 · 숫자는 일부만 잰다 — 모음 · 작게 본 판은 눈으로 본다")

if ZOOM:
    for f, r in res.items():
        im = Image.open(shots[f]).convert('RGB'); d = ImageDraw.Draw(im)
        rel = r.get('rel', {})
        marks = [x['box'] for k in ('붙음', '밑줄', '축', '띄어', '닿음') for x in rel.get(k, [])]
        marks += [b['box'] for b in r['boxes'] if (b.get('one') and abs(b['top'] - b['bot']) > 2) or tight(b)] + [o['ink'] for o in r['safe_out']]
        for bx in marks: d.rectangle([bx[0] - 6, bx[1] - 6, bx[2] + 6, bx[3] + 6], outline='#FF1E1E', width=4)
        st = pathlib.Path(f).stem
        if '--zoom-all' in sys.argv:   # 꼼꼼한 길 — 판 전체를 띠로
            H = im.height; top = max(0, (SAFE[0] - 60) if SAFE else 0); bot = min(H, (H - SAFE[1] + 60) if SAFE else H)
            k = 0; y = top
            while y < bot:
                k += 1; im.crop((0, y, im.width, min(bot, y + 480))).save(f'{ZOOM}/{st}_{k}.png'); y += 480
        else:   # 빠른 길 — 걸린 자리만(가까운 자리는 한 조각으로)
            groups = []
            for bx in sorted(marks, key=lambda b: b[1]):
                g = [bx[0] - 80, bx[1] - 80, bx[2] + 80, bx[3] + 80]
                if groups and inter(groups[-1], g) > 0:
                    G = groups[-1]; groups[-1] = [min(G[0], g[0]), min(G[1], g[1]), max(G[2], g[2]), max(G[3], g[3])]
                else: groups.append(g)
            for k, g in enumerate(groups, 1):
                im.crop((max(0, int(g[0])), max(0, int(g[1])), min(im.width, int(g[2])), min(im.height, int(g[3])))).save(f'{ZOOM}/{st}_걸림{k}.png')
    print('확대:', ZOOM, '(걸린 자리만 · <판>_걸림N.png)' if '--zoom-all' not in sys.argv else '(판 전체 띠)')

if opt('--at'):
    widths = [int(v) for v in opt('--at').split(',') if v.strip()]
    for f in files:
        im = Image.open(shots[f]).convert('RGB'); pad = 20
        smalls = [im.resize((w_, max(1, round(im.height * w_ / im.width))), Image.LANCZOS) for w_ in widths]
        rowh = max(s_.height for s_ in smalls) + 2 * pad; W_ = sum(s_.width for s_ in smalls) + pad * (len(smalls) + 1)
        sh = Image.new('RGB', (W_, rowh * 2))
        for row, bg in enumerate(('#FFFFFF', '#0F0F0F')):
            ImageDraw.Draw(sh).rectangle([0, row * rowh, W_, (row + 1) * rowh], fill=bg); x = pad
            for s_ in smalls: sh.paste(s_, (x, row * rowh + pad)); x += s_.width + pad
        out = os.path.join(ZOOM or '.', f'{pathlib.Path(f).stem}_작게.png'); sh.save(out)
    print('작게 본 판:', ZOOM or '.', '(<판>_작게.png · 밝은 / 어두운 바탕)')

if opt('--png'):
    os.makedirs(opt('--png'), exist_ok=True)
    for f in files:
        if f.lower().endswith(('.html', '.htm')): Image.open(shots[f]).save(os.path.join(opt('--png'), pathlib.Path(f).stem + '.png'))
    print('판 png:', opt('--png'))
if opt('--md'):
    import datetime
    md = [f"\n### 점검 · check.py · {datetime.datetime.now():%m-%d %H:%M}", '| 판 | 무게 | 걸린 것 |', '|---|---|---|']
    for f, r in res.items():
        md.append(f"| {pathlib.Path(f).stem} | {r['cx']} · {r['cy']} | {' / '.join(l.strip() for l in r.get('lines', [])) or '없음'} |")
    md.append('- 눈으로 본 것: (적는다) · 못 본 것: (적는다)')
    with open(opt('--md'), 'a', encoding='utf-8') as fh: fh.write('\n'.join(md) + '\n')
    print('기록:', opt('--md'))
if opt('--json'): json.dump(res, open(opt('--json'), 'w'), ensure_ascii=False, indent=1)
if opt('--sheet'):
    ims = [Image.open(shots[f]).convert('RGB') for f in files]
    th = 640; tiles = []
    for f, im in zip(files, ims):
        s = th / im.height; t = im.resize((int(im.width * s), th)); d = ImageDraw.Draw(t)
        r = res[f]; x, y = r['cx'] * t.width, r['cy'] * t.height
        d.line([t.width / 2, 0, t.width / 2, th], fill='#3B82F6', width=1); d.line([0, th / 2, t.width, th / 2], fill='#3B82F6', width=1)
        for rr in (14, 8): d.ellipse([x - rr, y - rr, x + rr, y + rr], outline='#E0452B', width=3)
        if SAFE:
            T_, B_, L_, R_ = SAFE; d.rectangle([L_ * s, T_ * s, t.width - R_ * s, th - B_ * s], outline='#F59E0B', width=1)
        tiles.append((f, t))
    W = sum(t.width for _, t in tiles) + 12 * (len(tiles) + 1)
    sh = Image.new('RGB', (W, th + 52), '#EDEAE4'); d = ImageDraw.Draw(sh); x = 12
    for f, t in tiles:
        sh.paste(t, (x, 40)); d.text((x, 12), f"{pathlib.Path(f).stem}  {res[f]['cx']} / {res[f]['cy']}", fill='#222'); x += t.width + 12
    sh.save(opt('--sheet'), quality=88); print('모음:', opt('--sheet'))
