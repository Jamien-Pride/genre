import json, math, sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]   # the repository root
src = open('gen.py', encoding='utf-8').read().split('# ---- A: three columns')[0]
exec(src)
d = json.load(open(REPO / 'data/engine/data.json')); T = d['tags']
groups = [(f['name'], [t for t in f['tags'] if t not in f.get('guest', [])]) for f in d['fams']]
homeof = {t: n for n, ts in groups for t in ts}; order = [n for n, _ in groups]; assert len(homeof) == 278
KEEP = {'R&B', 'Hip-Hop', 'Pop'}
def person(keep):
    songs = [s for s in d['songs'] if keep is None or any(homeof[g] in keep for g in s['g'])]
    cnt = [0] * len(T); out = []
    for s in songs:
        gs = [g for g in s['g'] if keep is None or homeof[g] in keep]
        for g in gs: cnt[g] += 1
        fam = {}
        for g in gs: fam[homeof[g]] = fam.get(homeof[g], 0) + 1
        out.append((min(fam, key=lambda k: (-fam[k], order.index(k))), len(fam)))
    return dict(cnt=cnt, songs=out, n=len(songs), subs=sum(1 for c in cnt if c), fams=len({homeof[t] for t in range(len(T)) if cnt[t]}))
ME, TWO = person(None), person(KEEP); mx = max(ME['cnt']); print({k: ME[k] for k in ('n', 'subs', 'fams')}, {k: TWO[k] for k in ('n', 'subs', 'fams')})
cap = lambda a, b: f'<div style="display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 18px"><span style="font-size: 15px; font-weight: 600">{a}</span><span style="font-size: 13px; letter-spacing: 0.06em; text-transform: uppercase; color: {MUT}">{b}</span></div>'
stat = lambda p: f'{p["n"]} songs · {p["subs"]} subgenres · {p["fams"]} genres'
capA, capB = cap('Jamien, 2026', stat(ME)), cap('A second listener', stat(TWO))
key = lambda t: f'<div style="font-size: 13px; color: {MUT}">{t}</div>'
shell = lambda inner: f"<div style='{ROOT.replace('min-height: 900px', 'min-height: 0')}; display: flex; flex-direction: column; gap: 28px; padding: 48px'>{inner}</div>"
svg = lambda label, body: f'<svg viewBox="0 0 480 480" role="img" aria-label="{label}" style="width: 100%; max-width: 560px; height: auto; display: block; margin: 0 auto">{body}</svg>'
two = lambda a, b: f'<div style="display: flex; flex-wrap: wrap; gap: 40px 64px"><div style="flex: 1 1 380px; min-width: 0; display: flex; flex-direction: column; gap: 14px">{a}</div><div style="flex: 1 1 380px; min-width: 0; display: flex; flex-direction: column; gap: 14px">{b}</div></div>'
# ---- K: ridges. Each subgenre owns a direction; the more songs, the more ridges reach out that way.
slots = []
for _, ts in groups: slots += sorted(ts, key=lambda t: -ME['cnt'][t]) + [None] * 3
def ridges(p):
    n = len(slots); raw = [0 if t is None else (math.log(1 + p['cnt'][t]) / math.log(1 + mx)) for t in slots]
    w = [math.exp(-(k * k) / (2 * 2.2 ** 2)) for k in range(-7, 8)]; sm = [sum(raw[(i + k) % n] * w[k + 7] for k in range(-7, 8)) / sum(w) for i in range(n)]
    top = max(max(sm), 1e-9); peak = 0.83                       # scaled to the listener's own deepest spot
    sm = [v / top for v in sm] if p is ME else [v / top * peak for v in sm]
    P = lambda th: (lambda x: sm[int(x) % n] * (1 - x % 1) + sm[(int(x) + 1) % n] * (x % 1))(th / (2 * math.pi) * n)
    K, r0, dr, o = 30, 16, 6.6, []
    for k in range(1, K + 1):
        tau, pts = (k - 0.5) / K, []
        for j in range(721):
            th = j / 720 * 2 * math.pi
            if P(th) >= tau:
                r = (r0 + k * dr) * (1 + 0.07 * math.sin(2 * th + 0.6) + 0.03 * math.sin(5 * th)); pts.append(f'{240 + r * math.cos(th - math.pi / 2):.1f},{240 + r * math.sin(th - math.pi / 2):.1f}')
            elif pts:
                if len(pts) > 2: o.append(f'<polyline points="{" ".join(pts)}"/>')
                pts = []
        if len(pts) > 2: o.append(f'<polyline points="{" ".join(pts)}"/>')
    return svg('A whorl of ridges drawn from one listener\'s songs', f'<g fill="none" stroke="{INK}" stroke-width="1.15" stroke-linecap="round">{"".join(o)}</g>')
K_ = shell(two(capA + ridges(ME), capB + ridges(TWO)) + key('Each subgenre owns a direction. The more songs there, the more ridges reach out that way.'))
# ---- L: one line. The genres are the ingredients of a single closed curve; change the mix and the curve changes.
def line(p):
    share = {n: 0 for n in order}
    for f, _ in p['songs']: share[f] += 1
    subs = {n: sum(1 for t in range(len(T)) if p['cnt'][t] and homeof[t] == n) for n in order}
    A = [(share[n] / p['n']) / (i + 1) ** 0.25 for i, n in enumerate(order)]; ph = [subs[n] * 0.37 for n in order]
    pts = []
    for j in range(2401):
        t = j / 2400 * 2 * math.pi; pts.append((sum(a * math.cos((i + 1) * t + ph[i]) for i, a in enumerate(A)), sum(a * math.sin((i + 1) * t + ph[i]) for i, a in enumerate(A))))
    m = max(max(abs(x), abs(y)) for x, y in pts); s = 205 / m
    return svg('One closed line drawn from one listener\'s mix of genres', f'<polyline fill="none" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round" points="{" ".join(f"{240 + x * s:.1f},{240 + y * s:.1f}" for x, y in pts)}"/>')
L_ = shell(two(capA + line(ME), capB + line(TWO)) + key('One unbroken line. Each genre bends it, in proportion to how much of the listening it holds.'))
# ---- M: seeds. Every dot is one song. Colour is its main genre; a bigger dot sits in more than one genre.
def hexof(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s, -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
    f = lambda v: round(255 * max(0, min(1, 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)))
    return '#%02x%02x%02x' % tuple(f(v) for v in rgb)
HUE = {n: hexof(0.5 if i % 2 == 0 else 0.38, 0.15, 20 + i * 360 / 11) for i, n in enumerate(order)}
def seeds(p):
    ss = sorted(p['songs'], key=lambda s: order.index(s[0])); o = []
    for i, (f, k) in enumerate(ss):
        r, th = 8.5 * math.sqrt(i + 0.5), i * 2.399963
        o.append(f'<circle cx="{240 + r * math.cos(th):.1f}" cy="{240 + r * math.sin(th):.1f}" r="{2.3 + 0.9 * (min(k, 3) - 1):.1f}" fill="{HUE[f]}"/>')
    return svg('A seed head of dots, one for each song', ''.join(o))
legend = '<div style="display: flex; flex-wrap: wrap; gap: 6px 18px">' + ''.join(f'<span style="display: inline-flex; align-items: center; gap: 7px; font-size: 13px"><span style="display: block; width: 10px; height: 10px; border-radius: 50%; background: {HUE[n]}"></span>{e(n)}</span>' for n in order) + '</div>'
M_ = shell(two(capA + seeds(ME), capB + seeds(TWO)) + legend + key('Every dot is one song. Colour is its main genre. A bigger dot sits in more than one genre.'))
HT = json.load(open('heights5.json')) if len(sys.argv) > 1 else {}
for f, (t, b) in {'Ridges.dc.html': ('A taste drawn as a whorl of ridges', K_), 'Line.dc.html': ('A taste drawn as one closed line', L_), 'Seeds.dc.html': ('A taste drawn as a seed head of songs', M_)}.items():
    open('project/' + f, 'w', encoding='utf-8').write(page(t, b, 1440, HT.get(f, 900))); print(f, HT.get(f, 900), len(b))
