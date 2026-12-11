import json, math, random, html
G, INK, POP, MUT = '#BBBEC6', '#1C1A17', '#B5EF9D', '#3D3B38'
F400, F600, FW = '/_blob/dac1a5ac6fd4fa04067e8943a71b344a', '/_blob/8d1a5d629c3e33d513d5e3ad869477cb', '/_blob/5a01324319f69f519666388625000cb0'
GENRES = [('R&B', 116), ('Jazz', 108), ('Afropop', 108), ('Electronic', 107), ('Hip-Hop', 100), ('Soul & Funk', 94), ('Amapiano', 92), ('Pop', 64), ('Rock', 54), ('Ambient', 39), ('Other', 28)]
SUBS = [('Soul', 38), ('Neo Soul', 32), ('Funk', 15), ('Quiet Storm', 15), ('Classic Soul', 12), ('Post-Disco', 4), ('Disco', 4), ('Motown', 3), ('Soul Blues', 3), ('Psychedelic Soul', 3), ('Northern Soul', 2), ('Philly Soul', 2)]
SONGS = [('I Love You More', 'Rene & Angela'), ('Is That Enough', 'Marvin Gaye'), ('Gloria', 'Enchantment'), ('Nite and Day', 'Al B. Sure!'), ('Whatever It Takes', 'Anita Baker'), ('Ready Or Not', 'After 7'), ('Payback Is A Dog', 'The Stylistics'), ('Feel the Fire - Live Version', 'Roberta Flack, Peabo Bryson'), ("I'm So Into You", 'Peabo Bryson'), ('Where Did We Go Wrong', 'L.T.D.'), ('Cherish the Day', 'Sade'), ('No Ordinary Love', 'Sade')]
e = html.escape
def sphere(seed=3, lit=True):
    r = random.Random(seed); R = 200; o = ['<svg viewBox="-215 -215 430 430" style="width: 100%; height: 100%; display: block" aria-hidden="true">']
    for rr, op in ((200, .9), (120, .55), (54, .55)): o.append(f'<circle r="{rr}" fill="none" stroke="{INK}" stroke-width="1" opacity="{op}"/>')
    for rx, rot in ((200, 20), (200, -35), (200, 70), (120, 10), (120, -50)): o.append(f'<ellipse rx="{rx}" ry="{rx*0.32:.0f}" transform="rotate({rot})" fill="none" stroke="{INK}" stroke-width="0.7" opacity="0.28"/>')
    pts = []
    for k in range(150):
        y = 1 - 2 * (k + .5) / 150; q = math.sqrt(1 - y * y); a = k * 2.39996; x, z = q * math.cos(a), q * math.sin(a); pts.append((x * R, y * R, z))
    hub = (-64, 38); sel = [p for p in pts if p[2] > 0.1 and (p[0] + 120) ** 2 + (p[1] - 60) ** 2 < 90 ** 2][:9]
    if lit:
        for p in sel: o.append(f'<line x1="{hub[0]}" y1="{hub[1]}" x2="{p[0]:.0f}" y2="{p[1]:.0f}" stroke="{INK}" stroke-width="1"/>')
        o.append(f'<line x1="{hub[0]}" y1="{hub[1]}" x2="14" y2="-10" stroke="{INK}" stroke-width="1"/>')
    for x, y, z in pts:
        on = lit and (x, y, z) in sel; o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{4 if on else 2.6 if z > 0 else 2}" fill="{INK}" opacity="{1 if on else (0.55 if z > 0 else 0.22) * (0.45 if lit else 1):.2f}"/>')
    for k in range(34):
        a = k * 2.39996; rr = 120 * math.sqrt(1 - (1 - 2 * (k + .5) / 34) ** 2); o.append(f'<circle cx="{rr*math.cos(a):.0f}" cy="{120*(1 - 2*(k+.5)/34):.0f}" r="2.4" fill="{INK}" opacity="{0.3 if lit else 0.6}"/>')
    for k in range(11): o.append(f'<circle cx="{54*math.cos(k*.571*math.pi):.0f}" cy="{54*math.sin(k*.9):.0f}" r="4.5" fill="{INK}" opacity="{0.35 if lit else 0.8}"/>')
    if lit: o.append(f'<circle cx="{hub[0]}" cy="{hub[1]}" r="6.5" fill="{POP}" stroke="{INK}" stroke-width="1.5"/><circle cx="14" cy="-10" r="6.5" fill="{POP}" stroke="{INK}" stroke-width="1.5"/>')
    o.append('</svg>'); return ''.join(o)
HELM = f'''<helmet>
<style>
@font-face{{font-family:"LT Superior";src:url({F400});font-weight:400}}
@font-face{{font-family:"LT Superior";src:url({F600});font-weight:600}}
@font-face{{font-family:"Nouvelle";src:url({FW})}}
body{{margin:0}}
a{{color:{INK}}}a:hover{{color:#000}}
button{{font:inherit;cursor:pointer}}
</style>
</helmet>'''
def page(title, body, w=1440, h=900):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{e(title)}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
{HELM}
{body}
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{{"$preview":{{"width":{w},"height":{h}}}}}'>
class Component extends DCLogic {{
renderVals() {{
return {{}};
}}
}}
</script>
</body>
</html>
'''
ROOT = f'font-family: "LT Superior", system-ui, sans-serif; color: {INK}; background: {G}; box-sizing: border-box; width: 100%; min-height: 900px'
mark = lambda px: f'<div style="font-family: Nouvelle, sans-serif; font-size: {px}px; line-height: 0.9; letter-spacing: -0.01em">GENRE</div>'
counts = f'<div style="font-size: 15px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em">550 songs &nbsp;·&nbsp; 278 subgenres &nbsp;·&nbsp; 11 genres</div>'
btn = lambda t, on=False: f'<button type="button" style="min-height: 44px; padding: 0 14px; background: {INK if on else "transparent"}; color: {G if on else INK}; border: 2px solid {INK}; font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.04em; white-space: nowrap">{e(t)}</button>'
def row(name, n, on=False, big=False):
    return f'<button type="button" style="display: flex; justify-content: space-between; align-items: center; gap: 12px; width: 100%; min-height: {52 if big else 46}px; padding: 0 14px; background: {INK if on else "transparent"}; color: {G if on else INK}; border: 0; border-bottom: 2px solid {INK}; font-size: {17 if big else 15}px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; text-align: left"><span>{e(name)}</span><span style="font-weight: 400">{n}</span></button>'
head = lambda n, t: f'<div style="display: flex; align-items: baseline; gap: 10px; padding: 14px 14px 10px; border-bottom: 2px solid {INK}"><span style="font-size: 13px; font-weight: 600; background: {INK}; color: {G}; padding: 2px 7px">{n}</span><span style="font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em">{t}</span></div>'
def song(t, a, on=False):
    return f'<div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; min-height: 60px; padding: 6px 14px; border-bottom: 2px solid {INK}; background: {"rgba(28,26,23,0.10)" if on else "transparent"}"><div style="min-width: 0"><div style="font-size: 17px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{e(t)}</div><div style="font-size: 14px; color: {MUT}">{e(a)}</div></div><div style="display: flex; gap: 8px; flex: none">{btn("Listen", on)}{btn("Save")}</div></div>'
# ---- A: three columns, sphere beside
A = f'''<div style='{ROOT}; display: flex; flex-direction: column'>
<div style="display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px; padding: 22px 28px 18px; border-bottom: 2px solid {INK}">{mark(54)}{counts}</div>
<div style="display: flex; flex-wrap: wrap; flex: 1; align-items: stretch">
<div style="flex: 1 1 220px; min-width: 0; border-right: 2px solid {INK}">{head(1, "Pick a genre")}{"".join(row(n, c, n == "Soul & Funk", True) for n, c in GENRES)}</div>
<div style="flex: 1 1 220px; min-width: 0; border-right: 2px solid {INK}">{head(2, "Narrow it down")}{"".join(row(n, c, n == "Quiet Storm") for n, c in SUBS)}</div>
<div style="flex: 2.1 1 420px; min-width: 0; border-right: 2px solid {INK}">{head(3, "Listen and save")}{"".join(song(t, a, k == 0) for k, (t, a) in enumerate(SONGS[:10]))}</div>
<div style="flex: 1.5 1 340px; min-width: 0; display: flex; flex-direction: column; padding: 18px 22px; gap: 10px"><div style="flex: 1; min-height: 340px; max-height: 520px">{sphere()}</div><div style="font-size: 14px; color: {MUT}">Quiet Storm: 15 songs, lit on the sphere.</div></div>
</div>
</div>'''
# ---- B: the genres are the front door, sized by how much of his listening they hold
def door(n, c):
    return f'<a href="#" style="display: grid; grid-template-columns: minmax(150px, 290px) minmax(0, 1fr) 48px; align-items: center; gap: 18px; min-height: 58px; border-bottom: 2px solid {INK}; text-decoration: none; color: {INK}"><span style="font-size: 30px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.01em; white-space: nowrap">{e(n)}</span><span style="display: block; height: 14px; width: {c / 116 * 100:.0f}%; background: {INK}"></span><span style="font-size: 17px; text-align: right">{c}</span></a>'
B = f'''<div style='{ROOT}; display: flex; flex-wrap: wrap; overflow: hidden'>
<div style="flex: 999 1 600px; min-width: 0; box-sizing: border-box; padding: 24px 36px 20px; display: flex; flex-direction: column; gap: 14px">
{mark(92)}
<div style="font-size: 21px; max-width: 34em">550 songs: my most played, plus what I liked this year. Each bar is how many of them sit in that genre. Pick one to start.</div>
<div style="border-top: 2px solid {INK}">{"".join(door(n, c) for n, c in GENRES)}</div>
</div>
<div style="flex: 1 1 420px; min-width: 0; min-height: 420px; position: relative"><div style="position: absolute; top: 50%; left: 6%; width: 760px; height: 760px; transform: translateY(-50%)">{sphere(5, False)}</div></div>
</div>'''
# ---- C: the sphere stays the hero; a shelf along the bottom holds genres, subgenres and songs
chip = lambda n, c, on=False: f'<button type="button" style="flex: none; min-height: 44px; padding: 0 14px; background: {INK if on else "transparent"}; color: {G if on else INK}; border: 2px solid {INK}; margin-right: -2px; font-size: 14px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.03em; white-space: nowrap">{e(n)} <span style="font-weight: 400">{c}</span></button>'
card = lambda t, a, on=False: f'<div style="flex: none; width: 236px; box-sizing: border-box; border: 2px solid {INK}; margin-right: -2px; padding: 12px 12px 12px; display: flex; flex-direction: column; gap: 10px; background: {"rgba(28,26,23,0.10)" if on else "transparent"}"><div style="min-width: 0"><div style="font-size: 16px; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{e(t)}</div><div style="font-size: 13px; color: {MUT}; overflow: hidden; text-overflow: ellipsis; white-space: nowrap">{e(a)}</div></div><div style="display: flex; gap: 8px">{btn("Listen", on)}{btn("Save")}</div></div>'
lane = lambda label, inner: f'<div style="display: flex; align-items: stretch; border-top: 2px solid {INK}"><div style="flex: none; width: 124px; box-sizing: border-box; padding: 14px 0 0 28px; font-size: 13px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.06em">{label}</div><div style="display: flex; flex: 1; min-width: 0; overflow-x: auto; padding: 10px 28px 10px 0">{inner}</div></div>'
C = f'''<div style='{ROOT}; display: flex; flex-direction: column'>
<div style="flex: 1; min-height: 500px; position: relative; display: flex; align-items: center; justify-content: center; padding: 20px">
<div style="position: absolute; top: 22px; left: 28px">{mark(54)}</div><div style="position: absolute; top: 30px; right: 28px">{counts}</div>
<div style="width: min(480px, 80%); aspect-ratio: 1 / 1">{sphere(7)}</div>
</div>
{lane("Genre", "".join(chip(n, c, n == "Soul & Funk") for n, c in GENRES))}
{lane("Subgenre", "".join(chip(n, c, n == "Quiet Storm") for n, c in SUBS))}
{lane("Songs", "".join(card(t, a, k == 0) for k, (t, a) in enumerate(SONGS[:8])))}
</div>'''
files = {'Main.dc.html': ('GENRE layout A: three columns', A), 'Door.dc.html': ('GENRE layout B: genres as the front door', B), 'Shelf.dc.html': ('GENRE layout C: sphere with a shelf', C)}
for f, (t, b) in files.items(): open('project/' + f, 'w', encoding='utf-8').write(page(t, b)); print(f, len(page(t, b)))
canvas = {"v": 3, "createdOnFiles": {"v": 1, "at": "2026-12-10T21:27:48Z"}, "title": "GENRE layout sketches: menus lead, sphere accompanies", "launch": {"view": "canvas"}, "pages": [],
  "boards": {"Main.dc.html": {"x": 0, "y": 0, "w": 1440, "h": 900, "title": "A · Three columns", "expand": "fill"}, "Door.dc.html": {"x": 1520, "y": 0, "w": 1440, "h": 900, "title": "B · Genres as the front door", "expand": "fill"}, "Shelf.dc.html": {"x": 3040, "y": 0, "w": 1440, "h": 900, "title": "C · Sphere with a shelf", "expand": "fill"}},
  "order": ["Main.dc.html", "Door.dc.html", "Shelf.dc.html"], "notes": {"t1": {"x": 0, "y": -300, "text": "GENRE: three ways the music menus could lead", "kind": "title1", "maxW": 4480}}, "designSystems": []}
json.dump(canvas, open('project/canvas.json', 'w'), ensure_ascii=False, indent=1)
