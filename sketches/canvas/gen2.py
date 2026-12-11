import json
src = open('gen.py', encoding='utf-8').read().split('# ---- A: three columns')[0]
exec(src)
G2 = [('R&B', 175), ('Soul & Funk', 165), ('Electronic', 139), ('Jazz', 136), ('Afropop', 133), ('Hip-Hop', 101), ('Amapiano', 92), ('Pop', 71), ('Ambient', 62), ('Rock', 54), ('Other', 28)]
intro = f'<div style="font-size: 19px; max-width: 27em">550 songs: my most played, plus what I liked this year. Each bar is how many of them sit in that genre. Pick one to start.</div>'
top = f'<div style="display: flex; flex-wrap: wrap; align-items: flex-end; justify-content: space-between; gap: 16px 40px">{mark(92)}{intro}</div>'
dome = f'<div style="flex: 1; min-height: 450px; position: relative; overflow: hidden"><div style="position: absolute; left: 50%; bottom: -473px; width: 946px; height: 946px; margin-left: -473px">{sphere(5, False)}</div></div>'
# ---- D: the genre list in three columns across the top, the sphere rising from the bottom edge
def cell(n, c):
    return f'<a href="#" style="display: grid; grid-template-columns: minmax(120px, 196px) minmax(0, 1fr) 40px; align-items: center; gap: 14px; min-height: 56px; border-bottom: 2px solid {INK}; text-decoration: none; color: {INK}"><span style="font-size: 26px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.01em; white-space: nowrap">{e(n)}</span><span style="display: block; height: 12px; width: {c / 175 * 100:.0f}%; background: {INK}"></span><span style="font-size: 16px; text-align: right">{c}</span></a>'
D = f'''<div style='{ROOT}; display: flex; flex-direction: column; overflow: hidden'>
<div style="box-sizing: border-box; padding: 26px 36px 0; display: flex; flex-direction: column; gap: 20px">
{top}
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 400px), 1fr)); column-gap: 36px; border-top: 2px solid {INK}">{"".join(cell(n, c) for n, c in G2)}</div>
</div>
{dome}
</div>'''
# ---- E: the genres stand in one line on the horizon, each a column as tall as its song count
def col(n, c):
    return f'<a href="#" style="display: flex; flex-direction: column; justify-content: flex-end; gap: 6px; min-width: 0; text-decoration: none; color: {INK}"><span style="font-size: 15px">{c}</span><span style="display: block; height: {c / 175 * 170:.0f}px; background: {INK}"></span><span style="display: flex; align-items: center; min-height: 44px; border-top: 2px solid {INK}; font-size: 14px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.02em; white-space: nowrap">{e(n)}</span></a>'
E = f'''<div style='{ROOT}; display: flex; flex-direction: column; overflow: hidden'>
<div style="box-sizing: border-box; padding: 26px 36px 0; display: flex; flex-direction: column; gap: 26px">
{top}
<div style="overflow-x: auto"><div style="display: grid; grid-template-columns: repeat(11, minmax(0, 1fr)); column-gap: 12px; align-items: end; min-width: 1240px">{"".join(col(n, c) for n, c in G2)}</div></div>
</div>
{dome}
</div>'''
for f, (t, b) in {'Dome.dc.html': ('GENRE layout D: genre list above a rising sphere', D), 'Horizon.dc.html': ('GENRE layout E: genres standing on the horizon', E)}.items():
    open('project/' + f, 'w', encoding='utf-8').write(page(t, b)); print(f, len(page(t, b)))
