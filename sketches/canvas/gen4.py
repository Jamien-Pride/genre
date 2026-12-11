import json, math
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]   # the repository root
src = open('gen.py', encoding='utf-8').read().split('# ---- A: three columns')[0]
exec(src)
d = json.load(open(REPO / 'data/engine/data.json')); T = d['tags']
cnt = [0] * len(T)
for s in d['songs']:
    for g in s['g']: cnt[g] += 1
groups = []                                   # main genre -> its own subgenres (shared ones stay with their first home), most songs first
for f in d['fams']:
    home = [t for t in f['tags'] if t not in f.get('guest', [])]
    groups.append((f['name'], sorted(home, key=lambda t: -cnt[t])))
assert sum(len(g[1]) for g in groups) == len(T) == 278
homeof = {t: n for n, ts in groups for t in ts}
KEEP = {'R&B', 'Hip-Hop', 'Pop'}              # contrast: the same year, keeping only songs that sit in these three
nsongs = [s for s in d['songs'] if any(homeof[g] in KEEP for g in s['g'])]
ncnt = [0] * len(T)
for s in nsongs:
    for g in s['g']:
        if homeof[g] in KEEP: ncnt[g] += 1
NW = dict(songs=len(d['songs']), subs=sum(1 for c in cnt if c), fams=len(groups)); NN = dict(songs=len(nsongs), subs=sum(1 for c in ncnt if c), fams=len(KEEP))
print(NW, NN, 'max', max(cnt))
mx = max(cnt); op = lambda c: 0.16 + 0.84 * math.log(1 + c) / math.log(1 + mx)
cap = lambda a, b: f'<div style="display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 18px"><span style="font-size: 15px; font-weight: 600">{a}</span><span style="font-size: 13px; letter-spacing: 0.06em; text-transform: uppercase; color: {MUT}">{b}</span></div>'
capW = cap('Jamien, 2026', f'{NW["songs"]} songs · {NW["subs"]} subgenres · {NW["fams"]} genres')
capN = cap('The same year, keeping only R&amp;B, hip-hop and pop', f'{NN["songs"]} songs · {NN["subs"]} subgenres · {NN["fams"]} genres')
key = lambda t: f'<div style="font-size: 13px; color: {MUT}">{t}</div>'
shell = lambda inner: f"<div style='{ROOT.replace('min-height: 900px', 'min-height: 0')}; display: flex; flex-direction: column; gap: 28px; padding: 48px'>{inner}</div>"
svg = lambda w, h, label, body: f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" style="width: 100%; height: auto; display: block">{body}</svg>'
# ---- H: a strip. One stripe per subgenre you played, darker = more songs. A wider taste is a longer strip.
def strip(c):
    x, o, labels, end = 0, [], [], [-99, -99]
    for name, ts in groups:
        ts = [t for t in ts if c[t]]
        if not ts: continue
        row = 0 if x > end[0] + 14 else 1; end[row] = x + len(name) * 8.2
        labels.append(f'<text x="{x}" y="{248 + row * 18}" font-size="11" letter-spacing="0.8" fill="{INK}">{e(name.upper())}</text>')
        for t in ts: o.append(f'<rect x="{x:.1f}" y="0" width="3" height="220" fill="{INK}" opacity="{op(c[t]):.2f}"/>'); x += 4.5
        x += 9
    return svg(1344, 272, 'A strip of stripes, one for each subgenre', ''.join(o) + ''.join(labels))
H = shell(f'{capW}{strip(cnt)}<div style="height: 20px"></div>{capN}{strip(ncnt)}{key("One stripe for each subgenre played. Darker means more songs.")}')
# ---- I: a fan. Every subgenre has a fixed direction; a ray appears if you played it, longer = more songs. A wider taste opens the fan.
def fan(c, labels):
    W, Hh, cx, cy, R0, R1 = 640, 330, 320, 316, 30, 250
    n = len(T) + 2 * (len(groups) - 1); k, o = 0, [f'<path d="M {cx - R1} {cy} A {R1} {R1} 0 0 1 {cx + R1} {cy}" fill="none" stroke="{INK}" stroke-width="0.5" opacity="0.35"/>']
    for name, ts in groups:
        k0 = k
        for t in ts:
            a = math.pi * (1 - (k + 0.5) / n); k += 1
            if not c[t]: continue
            r = R0 + 26 + (R1 - R0 - 32) * math.log(c[t]) / math.log(mx); x, y = cx + r * math.cos(a), cy - r * math.sin(a)
            o.append(f'<line x1="{cx + R0 * math.cos(a):.1f}" y1="{cy - R0 * math.sin(a):.1f}" x2="{x:.1f}" y2="{y:.1f}" stroke="{INK}" stroke-width="0.7"/><circle cx="{x:.1f}" cy="{y:.1f}" r="1.3" fill="{INK}"/>')
        if labels:
            a = math.pi * (1 - (k0 + k) / 2 / n); x, y = cx + (R1 + 10) * math.cos(a), cy - (R1 + 10) * math.sin(a)
            o.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="9.5" letter-spacing="0.6" fill="{INK}" text-anchor="{"end" if math.cos(a) < -0.15 else "start" if math.cos(a) > 0.15 else "middle"}">{e(name.upper())}</text>')
        k += 2
    return svg(W, Hh, 'A fan of rays, one for each subgenre', ''.join(o))
two = lambda a, b: f'<div style="display: flex; flex-wrap: wrap; gap: 40px 64px; align-items: flex-end"><div style="flex: 1 1 420px; min-width: 0; display: flex; flex-direction: column; gap: 18px">{a}</div><div style="flex: 1 1 420px; min-width: 0; display: flex; flex-direction: column; gap: 18px">{b}</div></div>'
I = shell(two(capW + fan(cnt, True), capN + fan(ncnt, False)) + key('Each subgenre has its own direction. A ray appears when it was played, and grows with the number of songs.'))
# ---- J: a tile card. One tile per subgenre, in a fixed place; filled if you played it, darker = more songs. A wider taste fills the card.
def tiles(c):
    o, k, cols, s, g = [], 0, 24, 20, 4
    for name, ts in groups:
        for t in ts:
            x, y = (k % cols) * (s + g), (k // cols) * (s + g); k += 1
            o.append(f'<rect x="{x}" y="{y}" width="{s}" height="{s}" fill="{INK}" opacity="{op(c[t]):.2f}"/>' if c[t] else f'<rect x="{x + .5}" y="{y + .5}" width="{s - 1}" height="{s - 1}" fill="none" stroke="{INK}" stroke-width="0.6" opacity="0.4"/>')
    return svg(cols * (s + g) - g, math.ceil(k / cols) * (s + g) - g, 'A card of tiles, one for each subgenre', ''.join(o))
J = shell(two(capW + tiles(cnt), capN + tiles(ncnt)) + key('One tile for each subgenre, always in the same place. Filled when it was played, darker with more songs.'))
import sys
HT = json.load(open('heights.json')) if len(sys.argv) > 1 else {}
for f, (t, b) in {'Strip.dc.html': ('Wide taste as a strip of stripes', H), 'Fan.dc.html': ('Wide taste as a fan of rays', I), 'Tiles.dc.html': ('Wide taste as a card of tiles', J)}.items():
    open('project/' + f, 'w', encoding='utf-8').write(page(t, b, 1440, HT.get(f, 900))); print(f, HT.get(f, 900))
