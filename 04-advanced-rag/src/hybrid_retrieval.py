
import math
import re
from collections import Counter

from src.graph_retrieval import HISTORY

STOP_WORDS = set(
    "a an the is are was were be been do does did "
    "we it its of to for in on at by and or "
    "what which who how when can must have has".split()
)


def normalize_query(query):
    query = re.sub(
        r"\b([ABC])\b",
        lambda m: f"Train {m.group(1)}",
        query,
    )
    query = re.sub(r"\btrain\s+train\b", "train", query, flags=re.I)
    return query


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w for w in words if w not in STOP_WORDS]


def bm25_scores(query, documents):
    tokens = [tokenize(doc) for doc in documents]
    query_tokens = set(tokenize(query))

    n = len(tokens)
    if not n:
        return []

    avgdl = sum(map(len, tokens)) / n or 1
    df = Counter(word for doc in tokens for word in set(doc))

    k1 = 1.5
    b = 0.75
    scores = []

    for doc in tokens:
        tf = Counter(doc)
        score = 0.0

        for term in query_tokens:
            freq = tf[term]
            if not freq:
                continue

            idf = math.log(
                1 + (n - df[term] + 0.5) / (df[term] + 0.5)
            )

            denominator = freq + k1 * (
                1 - b + b * len(doc) / avgdl
            )

            score += idf * freq * (k1 + 1) / denominator

        scores.append(score)

    return scores


def hybrid_select(query, scored, k):
    if not scored or k <= 0:
        return []

    query = normalize_query(query)
    history = bool(HISTORY.search(query))

    lexical = bm25_scores(
        query,
        [chunk["text"] for _, chunk in scored],
    )

    vector_order = sorted(
        range(len(scored)),
        key=lambda i: -scored[i][0],
    )

    lexical_order = sorted(
        range(len(scored)),
        key=lambda i: -lexical[i],
    )

    vector_rank = {
        i: rank + 1 for rank, i in enumerate(vector_order)
    }

    lexical_rank = {
        i: rank + 1 for rank, i in enumerate(lexical_order)
    }

    fused = {}

    for i, (_, chunk) in enumerate(scored):
        score = 1.0 / (10 + vector_rank[i])

        if lexical[i] > 0:
            score += 1.0 / (10 + lexical_rank[i])

        if chunk.get("status") == "superseded" and not history:
            score *= 0.65

        fused[i] = score

    picked = []
    used_files = Counter()

    while len(picked) < min(k, len(scored)):
        def gain(i):
            filename = scored[i][1]["file_name"]
            return fused[i] / (1 + 0.15 * used_files[filename])

        best = max(
            (i for i in fused if i not in picked),
            key=gain,
        )

        picked.append(best)
        used_files[scored[best][1]["file_name"]] += 1

    return [scored[i] for i in picked]
