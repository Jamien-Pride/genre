# Jamien's own genres from the spreadsheet (rows 17-126, plus the two older rows he changed), turned into subgenre tags.
import json, re
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]   # the repository root
RAW = {int(l.split('|', 1)[0]): l.split('|', 1)[1] for l in open(REPO / 'data/engine/filled.txt', encoding='utf-8').read().strip().split('\n')}
# one name for the same thing, however it was typed
SAME = {'neo-soul': 'neo soul', 'alt-pop': 'alternative pop', 'alt pop': 'alternative pop', 'synthpop': 'synth-pop', 'synth pop': 'synth-pop', 'electro-pop': 'electropop', 'nu-jazz': 'nu jazz', 'nu-disco': 'nu disco', 'trip-hop': 'trip hop',
        'southern hip-hop': 'southern hip hop', 'southern rap': 'southern hip hop', 'west coast rap': 'west coast hip-hop', 'uk rap': 'uk hip-hop', 'contemporary hip-hop': 'contemporary rap',
        'dream pop music': 'dream pop', 'indie electronic music': 'indie electronic', 'experimental sounds': 'experimental', '1980s soft-rock': 'soft rock', "'80s-inspired funk": 'funk', 'new french house': 'french house',
        'garage': 'uk garage', 'gospel r&b': 'gospel', 'mandé music': 'mandé', 'dance-punk revival': 'dance-punk'}
# typed as one thing, read as two
TWO = {'soft rock funk': ['soft rock', 'funk'], 'ambient contemporary jazz': ['ambient', 'contemporary jazz']}
def tags_of(cell):
    out = []
    for part in cell.split(','):
        for p in part.split('/'):
            p = re.sub(r'^and\s+', '', p.strip().lower()).strip(' )(').strip()
            if not p: continue
            for q in TWO.get(p, [p]):
                q = SAME.get(q, q)
                if q not in out: out.append(q)
    return out
# where the subgenres that are new with this round go, among the 8 main genres (first pass, as before)
FAM2 = {'R&B': ['psychedelic soul', 'pop soul', 'blue-eyed soul', 'deep soul', 'southern soul', 'gospel', 'synth funk', 'nu-funk'],
        'Afrobeats': ['afro-percussion', 'afro-funk', 'mandé'],
        'Electronic': ['uk bass', 'balearic beat', 'indie electronic', 'french house', 'alternative dance'],
        'Hip-Hop': ['contemporary rap', 'abstract hip-hop', 'indie hip-hop', 'psychedelic rap', 'melodic trap'],
        'Jazz': ['contemporary jazz', 'holiday jazz', 'traphousejazz'],
        'Ambient': ['ambient synth', 'classical'],
        'Other': ['alternative', 'alternative pop', 'electropop', 'synth-pop', 'psychedelic pop', 'atmospheric pop', 'sophisti-pop', 'jangle pop', 'folk-pop', 'pop rock', 'indie rock', 'experimental rock', 'krautrock', 'post-punk', 'new wave', 'dance-punk',
                  'indie folk', 'psychedelic folk', 'neo-folk', 'electronic folk', 'country', 'outlaw country', 'soundtrack', 'afro-latino', 'psychedelic'] }
if __name__ == '__main__':
    from collections import Counter
    d = json.load(open(REPO / 'data/engine/data.json')); have = set(d['tags']); fam2 = {t: f for f, ts in FAM2.items() for t in ts}; c = Counter()
    for r, cell in RAW.items():
        if cell.startswith('['): continue
        for t in tags_of(cell): c[t] += 1
    new = [t for t in c if t not in have]
    print('tags used', len(c), '| already in the piece', len(c) - len(new), '| new', len(new)); print('new without a main genre:', [t for t in new if t not in fam2]); print('placed but unused:', [t for t in fam2 if t not in new])
    print('existing:', ', '.join('%s %d' % (t, n) for t, n in c.most_common() if t in have)); print('new:', ', '.join('%s %d (%s)' % (t, c[t], fam2.get(t, '?')) for t in sorted(new, key=lambda t: -c[t])))
