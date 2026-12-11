import json, re, unicodedata, itertools, math, sys, numpy as np
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]   # the repository root
sys.path.insert(0, str(Path(__file__).resolve().parent)); from mapping import ALIAS, FAM
from collections import Counter
G = json.load(open(REPO / 'data/engine/genre_data.json', encoding='utf-8')); P = json.load(open(REPO / 'data/engine/liked2026.json', encoding='utf-8'))
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()).strip()
key = lambda t, a: (norm(t), norm(a.split(',')[0]))
tags = list(G['tags']); tix = {t: k for k, t in enumerate(tags)}
fams = [dict(name=f['name'], tags=list(f['tags'])) for f in G['fams']]; fix = {f['name']: k for k, f in enumerate(fams)}; fam_of = {t: f for f, ts in FAM.items() for t in ts}
songs = [dict(t=s['t'], a=s['a'], id=s['id'], g=list(s['g'])) for s in G['songs']]; at = {key(s['t'], s['a']): k for k, s in enumerate(songs)}
added = dup = matched = untagged = 0
for s in P:
    k = key(s['t'], s['a'])
    if k in at:
        if 'sp' in songs[at[k]]: dup += 1
        else: songs[at[k]]['sp'] = s['sp']; matched += 1
        continue
    if not s['g']: untagged += 1; continue
    g = []
    for t in s['g']:
        t = ALIAS.get(t, t)
        if t not in tix: tix[t] = len(tags); tags.append(t); fams[fix[fam_of[t]]]['tags'].append(tix[t])
        if tix[t] not in g: g.append(tix[t])
    at[k] = len(songs); songs.append(dict(t=s['t'], a=s['a'], sp=s['sp'], g=g)); added += 1
# ---- the songs Jamien gave genres to by hand in the spreadsheet (rows 17 to 126), and the two older rows he changed
from filled import RAW, tags_of, FAM2
fam_of.update({t: f for f, ts in FAM2.items() for t in ts})
def tag_ix(t):
    if t not in tix: tix[t] = len(tags); tags.append(t); fams[fix[fam_of[t]]]['tags'].append(tix[t])
    return tix[t]
sheet = json.load(open(REPO / 'data/engine/sheet_new_rows.json', encoding='utf-8')); byk = {}
for s in P: byk.setdefault(key(s['t'], s['a']), s)
hand = skipped = 0
for n, row in enumerate(sheet):
    r = 17 + n; t0, a0 = row[0].lstrip("'"), row[1].lstrip("'"); cell = RAW[r]
    if cell.startswith('['): skipped += 1; continue
    src = byk[key(t0, a0)]; title = 'Sometimes' if r == 92 else src['t']   # row 92: he shortened the title
    g = []
    for t in tags_of(cell):
        if tag_ix(t) not in g: g.append(tag_ix(t))
    assert key(title, src['a']) not in at, title; at[key(title, src['a'])] = len(songs); songs.append(dict(t=title, a=src['a'], sp=src['sp'], g=g)); hand += 1
for r, (t0, a0) in {5: ('House Money', 'Baby Keem'), 14: ('The Smooth Kind', 'Larry June')}.items():
    songs[at[key(t0, a0)]]['g'] = [tag_ix(t) for t in tags_of(RAW[r])]
print('by hand from the spreadsheet', hand, '| told to leave out', skipped)
# ---- one-off additions Jamien asked for in chat
fam_of['traditional nigerian apala'] = 'Afrobeats'; apala = [s for s in songs if 'Terry Apala' in s['a']]
for s in apala:
    if tag_ix('traditional nigerian apala') not in s['g']: s['g'].append(tag_ix('traditional nigerian apala'))
print('traditional nigerian apala added to', [(s['t'], s['a']) for s in apala])
N, NT = len(songs), len(tags)
# ---- regroup the subgenres under the main genres of scheme.py, biggest first, Other last
from scheme import main_of, ALSO
cur = {t: f['name'] for f in fams for t in f['tags']}; new = {t: main_of(tags[t], cur[t]) for t in range(NT)}
also = {t: [k for k in ALSO.get(tags[t], []) if k != new[t]] for t in range(NT)}; assert all(k in set(new.values()) for ks in also.values() for k in ks) and all(n in tags for n in ALSO)
size = lambda name: sum(1 for s in songs if any(new[t] == name or name in also[t] for t in s['g']))
names = sorted(set(new.values()), key=lambda k: (k == 'Other', -size(k)))
fams = [dict(name=k, tags=[t for f in fams for t in f['tags'] if new[t] == k] + [t for t in range(NT) if k in also[t]], guest=[t for t in range(NT) if k in also[t]]) for k in names]; fix = {f['name']: k for k, f in enumerate(fams)}
print('songs', N, '| already in the piece and matched', matched, '| added', added, '| left out: no genre', untagged, ', repeat', dup, '| subgenres', NT)
carried = [sum(1 for s in songs if t in s['g']) for t in range(NT)]
print('subgenres left with no song after his changes:', [tags[t] for t in range(NT) if not carried[t]]); assert min(carried) >= 1
# what the subgenre row lists for each genre: those on two or more songs, most songs first, at most 24
for f in fams:
    r = sorted([t for t in f['tags'] if carried[t] >= 2], key=lambda t: -carried[t])[:24]; f['row'] = r if len(f['tags']) > 16 else list(f['tags'])
    print('  %-10s %3d subgenres, %2d in the row, %3d songs' % (f['name'], len(f['tags']), len(f['row']), sum(1 for s in songs if any(t in f['tags'] for t in s['g']))))
# ---- placement, as in the first build: songs that share subgenres pull together, then snap to an even lattice
sets = [set(s['g']) for s in songs]; W = np.zeros((N, N))
inv = np.array([1 / c for c in carried]); M = np.zeros((N, NT)); 
for i, s in enumerate(songs): M[i, s['g']] = 1
W = (M * inv) @ M.T; np.fill_diagonal(W, 0)
rng = np.random.default_rng(11); X = rng.normal(size=(N, 3)); X /= np.linalg.norm(X, axis=1, keepdims=True); Wn = W / W.max(); k = 99 / N
for it in range(900):
    cool = 1 - it / 900; D = X[:, None, :] - X[None, :, :]; dist = np.linalg.norm(D, axis=2) + 1e-6
    rep = (D / dist[..., None] ** 3).sum(axis=1) * 0.012 * k; att = (Wn[..., None] * -D).sum(axis=1) * 0.9 * k
    X += (rep + att) * (0.05 + 0.25 * cool); X /= np.linalg.norm(X, axis=1, keepdims=True)
ga = math.pi * (3 - math.sqrt(5)); L = np.array([[math.sqrt(1 - y * y) * math.cos(ga * q), y, math.sqrt(1 - y * y) * math.sin(ga * q)] for q, y in ((q, 1 - 2 * (q + 0.5) / N) for q in range(N))])
from scipy.optimize import linear_sum_assignment
cost = ((X[:, None, :] - L[None, :, :]) ** 2).sum(axis=2); r, c = linear_sum_assignment(cost); Q = np.zeros_like(X); Q[r] = L[c]
def meanang(Y):
    A = np.degrees(np.arccos(np.clip(Y @ Y.T, -1, 1))); iu = np.triu_indices(N, 1); sh = W[iu] > 0; return A[iu][sh].mean(), A[iu][~sh].mean()
print('free layout: sharing pairs %.0f deg apart, others %.0f' % meanang(X)); print('even layout: sharing pairs %.0f deg apart, others %.0f' % meanang(Q)); print('pairs sharing a subgenre', int((W > 0).sum() / 2))
def spread(Y, minang, iters=300):
    Y = Y.copy()
    for _ in range(iters):
        D = Y[:, None, :] - Y[None, :, :]; dist = np.linalg.norm(D, axis=2) + np.eye(len(Y)); push = np.clip(minang - dist, 0, None)[..., None] * D / dist[..., None]
        Y += push.sum(axis=1) * 0.3; Y /= np.linalg.norm(Y, axis=1, keepdims=True)
    return Y
TP = np.array([Q[[i for i in range(N) if t in sets[i]]].sum(axis=0) for t in range(NT)]); TP += rng.normal(size=TP.shape) * 1e-3; TP /= np.linalg.norm(TP, axis=1, keepdims=True); TP = spread(TP, 0.14)
dT = np.linalg.norm(TP[:, None, :] - TP[None, :, :], axis=2) + np.eye(NT) * 9; print('closest two subgenres: %.3f apart' % dT.min())
FP = np.array([sum(TP[t] * carried[t] for t in f['tags']) for f in fams]); FP /= np.linalg.norm(FP, axis=1, keepdims=True); FP = spread(FP, 0.75)
rd = lambda Y: [[round(float(v), 4) for v in p] for p in Y]
data = {'songs': [dict(s, p=q) for s, q in zip(songs, rd(Q))], 'tags': tags, 'tp': rd(TP), 'fams': fams, 'fp': rd(FP)}
json.dump(data, open(REPO / 'data/engine/data.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('data bytes', len(json.dumps(data, ensure_ascii=False)))
print('songs with a Spotify id', sum(1 for s in songs if 'sp' in s), '| with a Tidal id', sum(1 for s in songs if 'id' in s))
