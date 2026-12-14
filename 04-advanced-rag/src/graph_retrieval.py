# reference-graph retrieval: follow the ids that plant documents share
import math
import re
from collections import Counter

SEEDS = 2       # chunks taken on vector similarity alone
ALPHA = 0.15    # weight of one rare shared id against cosine similarity
PENALTY = 0.10  # superseded chunks, unless the question asks about history

HISTORY = re.compile(r"supersed|previous|legacy|\bold\b|\bv3|chang|before", re.I)


def entities(text: str) -> set[str]:
    found: set[str] = set()
    found |= {f"train:{m}" for m in re.findall(r"\btrain\s+([abc])\b", text, re.I)}
    for lo, hi in re.findall(r"K9-(\d{4})\s+through\s+K9-(\d{4})", text, re.I):
        found |= {f"lot:{n}" for n in range(int(lo), int(hi) + 1)}
    found |= {f"lot:{m}" for m in re.findall(r"K9-(\d{4})", text, re.I)}
    found |= {m.upper() for m in re.findall(r"\b(W-\d+|OUT-\d+|IN-\d+|TRIP-HP-\d+|S[1-4])\b", text, re.I)}
    found |= {f"file:{m}" for m in re.findall(r"\b\d{3,4}_[a-z0-9_]+\.(?:md|json)", text)}
    return found


def chunk_entities(chunk: dict) -> set[str]:
    # the header names the chunk's own file, so it also links back to references
    return entities(chunk["text"]) | {f"file:{chunk['file_name']}"}


def graph_select(query: str, scored: list[tuple[float, dict]], k: int) -> list[tuple[float, dict]]:
    """scored = (cosine, chunk) for every candidate. returns k of them."""
    if not scored:
        return []
    ents = [chunk_entities(c) for _, c in scored]
    df = Counter(e for s in ents for e in s)
    history = bool(HISTORY.search(query))
    base = [
        s - (PENALTY if c.get("status") == "superseded" and not history else 0.0)
        for s, c in scored
    ]
    order = sorted(range(len(scored)), key=lambda i: -base[i])
    picked = order[: min(SEEDS, k)]
    frontier = entities(query).union(*(ents[i] for i in picked))

    while len(picked) < min(k, len(scored)):
        def gain(i: int) -> float:
            link = sum(1.0 / math.sqrt(df[e]) for e in ents[i] & frontier)
            return base[i] + ALPHA * min(link, 2.0)

        best = max((i for i in order if i not in picked), key=gain)
        picked.append(best)
        frontier |= ents[best]
    return [scored[i] for i in picked]
