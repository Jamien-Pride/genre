import json
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]   # the repository root
src = open(REPO / 'source/build/sphere.tpl.html', encoding='utf-8').read().split('\n')
L = lambda a, b: '\n'.join(src[a - 1:b])          # 1-based inclusive line range of the original GENRE build
def rep(s, a, b, n=1):
    assert s.count(a) == n, (s.count(a), a[:80]); return s.replace(a, b)
head = L(1, 134)
head = head.replace(src[6], '<meta name="claude:search" content="GENRE: one listener\'s 99 most-played songs as a sphere of three nested shells. Songs sit on the outside, each next to songs it shares subgenres with; the 90 subgenres sit on a middle shell and the 8 genres at the core, each shell drawn with curved lines on its surface. A bar across the top lists the genres and their subgenres; picking one lights its songs, draws its lines straight from shell to shell and lists the songs in a side panel. Each song\'s card opens it in Spotify, Apple Music or Tidal. Drag to turn, scroll or pinch to come closer, and names appear a layer at a time as you do. A music map, network globe or interactive art piece.">')
head = head.replace(src[8], '/* Layout: the sphere fills the stage; a square-cornered genre bar is fixed to the top; the wordmark sits bottom left and two zoom buttons bottom right; the song list is a panel on the right (a bottom sheet on phones). */')
head = rep(head, 'aria-label="A sphere of 99 dots, one per song, with lines joining songs that share a genre. Use the genre bar to list the songs."', 'aria-label="A sphere of three nested shells: 99 songs outside, 90 subgenres in the middle, 8 genres at the core. Use the genre bar to list the songs."')
head = rep(head, '<h1 class="mark" id="mark">GENRE</h1>', '<h1 class="mark" id="mark">GENRE</h1>\n<div class="ctl"><button type="button" id="out" aria-label="Zoom out">&minus;</button><button type="button" id="in" aria-label="Zoom in">+</button></div>')
head = rep(head, '.nav{font-family', '.ctl{position:absolute;right:20px;bottom:16px;display:flex;z-index:1}\n.ctl button{height:32px;min-width:36px;padding:0 11px;margin-left:calc(var(--bw) * -1);background:var(--bg);border:var(--bw) solid var(--ink);font-size:.8125rem;font-weight:var(--mw,600);cursor:pointer}\n.ctl button:focus-visible{outline:2px solid var(--ink);outline-offset:2px}\n@media (hover:hover){.ctl button:hover{background:var(--ink);color:var(--bg)}}\n.nav{font-family')
head = rep(head, '.mark{left:16px;bottom:10px}', '.mark{left:16px;bottom:10px}.ctl{right:12px;bottom:calc(10px + (var(--gs,1.05) - 0.5) * 80px)}\n.subs{flex-wrap:nowrap;width:auto;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;overscroll-behavior-x:contain;touch-action:pan-x}.subs::-webkit-scrollbar{display:none}   /* on a phone the subgenres are one line you swipe sideways, not several stacked rows */')
# the side menu: no rule under its heading, black rules between tracks (none after the last one in a list), black track numbers
head = rep(head, '.ph{display:flex;align-items:flex-start;gap:12px;padding:16px 16px 14px 20px;border-bottom:1px solid var(--line)}', '.ph{display:flex;align-items:flex-start;gap:12px;padding:16px 16px 14px 20px}')
head = rep(head, '.rows li{display:flex;align-items:stretch;border-bottom:1px solid var(--line)}', '.rows li{display:flex;align-items:stretch;border-bottom:1px solid var(--ink)}\n.rows li:last-child{border-bottom:0}')
head = rep(head, '.rows .n{flex:none;width:2ch;color:var(--muted);', '.rows .n{flex:none;width:2ch;color:var(--ink);')
head = rep(head, 'padding:5px 8px;background:var(--pop);color:var(--ink);border:1px solid var(--ink);font-size:.75rem;', 'padding:5px 8px;background:var(--ink);color:var(--bg);border:1px solid var(--ink);font-size:.75rem;')   # the genre label above each list: black, for the first pick as well as the second
bar = L(248, 302)
bar = rep(bar, "$('close').addEventListener('click', () => { const c0 = [cx, cy, baseR]; sel.forEach((s, k) => retire(s, k)); sel = []; active = -1; focus = null; allOpen = false; render(); go(null, 1, c0); });",
               "$('close').addEventListener('click', () => { sel.forEach((s, k) => retire(s, k)); sel = []; active = -1; focus = null; allOpen = false; render(); reframe(); });")
pan = L(304, 364)
pan = rep(pan, "union.size + ' songs' +", "union.size + (union.size === 1 ? ' song' : ' songs') +")
js = open(REPO / 'source/shells/src/a.js', encoding='utf-8').read() + bar + '\n\n' + pan + '\n' + open(REPO / 'source/shells/src/b.js', encoding='utf-8').read()
g = json.load(open(REPO / 'data/engine/genre_data.json', encoding='utf-8')); m = json.load(open(REPO / 'source/marry/data.json', encoding='utf-8'))
assert [s['t'] for s in g['songs']] == [s['t'] for s in m['songs']] and g['tags'] == m['tags']
data = {'songs': [dict(s, p=q['p']) for s, q in zip(g['songs'], m['songs'])], 'tags': g['tags'], 'tp': m['tp'], 'fams': g['fams'], 'fp': m['fp']}
js = js.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
out = head + '\n<script>\n' + js + '</script>\n</body>\n</html>\n'
open(REPO / 'sphere-build/99-songs/index.html', 'w', encoding='utf-8').write(out); print(len(out))
