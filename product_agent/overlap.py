"""Flags requests that overlap, so the product manager can merge them before both get staffed."""
import re
from itertools import combinations

from .config import settings

STOP = set("""a an and are as at be but by can do every for from get has have how in into is it its
just more most much not of on or our out so that the their them then there they this to up we what
when which who will with would us about after all also any been before each so us your one per
month day hours hour make made need needs want""".split())


def _words(r):
    text = f"{r['title']} {r.get('request_text', '')}".lower()
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", text) if w not in STOP and len(w) > 2}


def similarity(a, b):
    """Blend of shared systems and shared wording (Jaccard), 0-1."""
    sa, sb = {s.lower() for s in a["systems"]}, {s.lower() for s in b["systems"]}
    wa, wb = _words(a), _words(b)
    sys_sim = len(sa & sb) / len(sa | sb) if sa | sb else 0
    word_sim = len(wa & wb) / len(wa | wb) if wa | wb else 0
    return round(0.5 * sys_sim + 0.5 * word_sim, 2)


def find_overlaps(requests):
    """Pairs above the threshold, most similar first. Declared dependencies aren't flagged."""
    out = []
    for a, b in combinations(requests, 2):
        if b["id"] in a.get("depends_on", []) or a["id"] in b.get("depends_on", []):
            continue
        sim = similarity(a, b)
        if sim >= settings()["overlap_threshold"]:
            shared = sorted({s for s in a["systems"]} & {s for s in b["systems"]})
            words = sorted(_words(a) & _words(b))[:8]
            out.append({"a": a["id"], "b": b["id"], "similarity": sim, "shared_systems": shared, "shared_words": words})
    return sorted(out, key=lambda x: -x["similarity"])
