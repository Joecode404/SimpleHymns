"""Conservative library display policy. Never alters lyrics or saved services."""
from hymn_parts import blocks, get

def verse_count(h):
    parts, order = get(h)
    return sum(1 for p in parts if p['id'] in order and not any(x in p['label'].casefold() for x in ('chorus','refrain')))

def hidden(h):
    if h['id'] in ('notice','pd-doxology'): return False
    if h.get('completeness') in ('Reviewed wording and singing order','Local wording — user supplied'): return False
    # A short historical selection is not proof of incompleteness; quarantine, never delete.
    return len(blocks(h['text'])) <= 2 and bool(h.get('completeness'))

def group(h): return h.get('version_of') or h['id']
def preferred(rows):
    groups={}
    for h in rows:
        g=group(h)
        if g not in groups or rank(h)>rank(groups[g]):groups[g]=h
    return list(groups.values())
def rank(h):
    return (h.get('completeness')=='Reviewed wording and singing order',verse_count(h),len(blocks(h['text'])))
