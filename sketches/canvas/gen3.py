import json, math, random
src = open('gen.py', encoding='utf-8').read().split('# ---- A: three columns')[0]
exec(src)
G2 = [('R&B', 175), ('Soul & Funk', 165), ('Electronic', 139), ('Jazz', 136), ('Afropop', 133), ('Hip-Hop', 101), ('Amapiano', 92), ('Pop', 71), ('Ambient', 62), ('Rock', 54), ('Other', 28)]
def quiet(shells):
    # the same three shells, drawn as lightly as they can be: small dots, hairlines or none
    o = ['<svg viewBox="-215 -215 430 430" style="width: 100%; height: 100%; display: block" aria-hidden="true">']
    if shells:
        for rr in (200, 120, 54): o.append(f'<circle r="{rr}" fill="none" stroke="{INK}" stroke-width="0.35" opacity="0.7"/>')
    for n, R, r0 in ((420, 200, 1.05), (70, 120, 1.25), (11, 54, 1.9)):
        for k in range(n):
            y = 1 - 2 * (k + .5) / n; q = math.sqrt(1 - y * y); a = k * 2.39996 + R; x, z = q * math.cos(a), q * math.sin(a)
            o.append(f'<circle cx="{x * R:.1f}" cy="{y * R:.1f}" r="{r0 * (1 if z > 0 else 0.7):.2f}" fill="{INK}" opacity="{0.9 if z > 0 else 0.3}"/>')
    o.append('</svg>'); return ''.join(o)
dome = lambda shells: f'<div style="flex: 1; min-height: 450px; position: relative; overflow: hidden"><div style="position: absolute; left: 50%; bottom: -473px; width: 946px; height: 946px; margin-left: -473px">{quiet(shells)}</div></div>'
head = f'<div style="display: flex; align-items: baseline; justify-content: space-between; gap: 24px">{mark(30)}<div style="font-size: 13px; letter-spacing: 0.08em; text-transform: uppercase">550 songs</div></div>'
# ---- F: one quiet line of names, a small count beside each
name = lambda n, c: f'<a href="#" style="display: inline-flex; align-items: baseline; gap: 6px; min-height: 44px; padding: 10px 0; box-sizing: border-box; text-decoration: none; color: {INK}; white-space: nowrap"><span style="font-size: 19px; letter-spacing: 0.06em; text-transform: uppercase">{e(n)}</span><span style="font-size: 12px; color: {MUT}">{c}</span></a>'
F = f'''<div style='{ROOT}; display: flex; flex-direction: column; overflow: hidden'>
<div style="box-sizing: border-box; padding: 40px 48px 0; display: flex; flex-direction: column; gap: 150px">
{head}
<div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 6px 34px; max-width: 1040px; margin: 0 auto">{"".join(name(n, c) for n, c in G2)}</div>
</div>
{dome(True)}
</div>'''
# ---- G: no numbers and no bars; the size of each name is its song count
size = lambda c: round(20 + (c - 28) / (175 - 28) * 44)
word = lambda n, c: f'<a href="#" style="display: inline-flex; align-items: center; min-height: 44px; text-decoration: none; color: {INK}; font-size: {size(c)}px; line-height: 1; letter-spacing: -0.01em; white-space: nowrap">{e(n)}</a>'
Gm = f'''<div style='{ROOT}; display: flex; flex-direction: column; overflow: hidden'>
<div style="box-sizing: border-box; padding: 40px 48px 0; display: flex; flex-direction: column; gap: 96px">
{head}
<div style="display: flex; flex-wrap: wrap; align-items: baseline; justify-content: center; gap: 14px 40px; max-width: 1180px; margin: 0 auto">{"".join(word(n, c) for n, c in G2)}</div>
</div>
{dome(False)}
</div>'''
for f, (t, b) in {'Quiet.dc.html': ('GENRE layout F: one quiet line of genres', F), 'Type.dc.html': ('GENRE layout G: genre names sized by song count', Gm)}.items():
    open('project/' + f, 'w', encoding='utf-8').write(page(t, b)); print(f, len(page(t, b)))
