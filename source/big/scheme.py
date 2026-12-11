# Main genres drawn along where the songs really cluster, named with words a stranger knows. A sketch for Jamien to react to.
import re
def main_of(name, current):
    n = name
    # Jamien: the broad term for African diasporic music primarily from West African countries is Afropop; Afrobeats and the rest live under it. Amapiano stays its own: a distinct South African movement.
    if current == 'Afrobeats' or n in ('afro r&b', 'afro soul'): return 'Afropop'
    if current == 'R&B': return 'Soul & Funk' if re.search(r'soul|motown|quiet storm|disco|funk|gospel', n) else 'R&B'
    if current == 'Other':
        if re.search(r'latin|salsa|merengue|son cubano|cha cha|timba|mambo|bolero|reggaeton|samba|mpb|forr|axé', n): return 'Other'
        if re.search(r'reggae|rocksteady|^dub$|lovers|dancehall|ragga|soca|riddim', n): return 'Other'
        if re.search(r'rock|metal|punk|shoegaze|psychedel|britpop|krautrock|new wave|slowcore|folk|country|singer-songwriter', n): return 'Rock'
        if re.search(r'pop|^alternative$|^indie$', n): return 'Pop'
        return 'Other'
    return current

# A subgenre can also sit under other main genres (Jamien, Dec 10: "afro tech is both Afropop and Electronic"; afro house likewise).
# Its first home stays the one main_of() gives; these are the extra ones.
ALSO = {'afro tech': ['Afropop'], 'afro house': ['Afropop'],
        # Dec 10, "do the rest of them that weren't moved"
        'nigerian drill': ['Afropop'], 'afropiano': ['Afropop'], 'bongo piano': ['Afropop'], 'maskandi': ['Afropop'],
        'gqom': ['Electronic'], 'bacardi': ['Electronic'],
        'afro r&b': ['R&B'], 'afro soul': ['Soul & Funk'], 'afro-funk': ['Soul & Funk'],
        'ambient jazz': ['Ambient'], 'jazz house': ['Jazz'], 'jazz beats': ['Jazz'], 'jazz rap': ['Jazz'], 'soul jazz': ['Soul & Funk'], 'jazz pop': ['Pop'], 'jazz funk': ['Soul & Funk'], 'traphousejazz': ['Electronic', 'Hip-Hop'],
        'idm': ['Electronic'], 'downtempo': ['Electronic'],
        'pop rap': ['Pop'], 'g-funk': ['Soul & Funk'], 'trap soul': ['Hip-Hop', 'R&B'],
        'italo disco': ['Soul & Funk'], 'nu disco': ['Soul & Funk'], 'disco house': ['Soul & Funk'], 'funky house': ['Soul & Funk'],
        'electropop': ['Electronic'], 'pop soul': ['Pop'], 'folk-pop': ['Pop'], 'pop rock': ['Pop'], 'psychedelic pop': ['Pop'], 'electronic folk': ['Electronic'], 'dance-punk': ['Electronic']}
