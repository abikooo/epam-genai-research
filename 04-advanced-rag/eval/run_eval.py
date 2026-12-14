
import argparse
import hashlib
import json
import math
import random
import re
import time
from datetime import datetime
from pathlib import Path

from eval.distractors import DISTRACTORS
from eval.questions import QUESTIONS
from src.config import settings
from src.graph_retrieval import graph_select
from src.hybrid_retrieval import hybrid_select
from src.ingest import load_all_chunks
from src.parent_retrieval import group_parent_documents
from src.query_expansion import expand_query


HERE = Path(__file__).resolve().parent
CACHE = HERE / "embedding_cache.json"
REWRITE_CACHE = HERE / "rewrite_cache.json"
REPORT = HERE.parent / "REPORT.md"

CONFIGS = {
    "baseline": (False, "vector"),
    "iter1_chunking": (True, "vector"),
    "iter2_graph": (True, "graph"),
    "iter3_hybrid": (True, "hybrid"),
    "iter4_rewrite": (True, "rewrite"),
    "iter5_parent": (True, "parent"),
    "iter6_expansion": (True, "expansion"),
}

KS = (3, 4, 6)
PRIMARY_K = 4


def normalise(v):
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]


def offline_embed(texts):
    out = []

    for t in texts:
        v = [0.0] * 512

        for w in re.findall(r"[a-z0-9-]+", t.lower()):
            index = int(
                hashlib.md5(w.encode()).hexdigest(), 16
            ) % 512

            v[index] += 1

        out.append(v)

    return out


def embed_all(texts, offline):
    if offline:
        return {
            t: normalise(v)
            for t, v in zip(texts, offline_embed(texts))
        }

    from src.embeddings import EmbeddingsClient

    cache = (
        json.loads(CACHE.read_text(encoding="utf-8"))
        if CACHE.exists()
        else {}
    )

    def key(t):
        return hashlib.sha256(
            f"{settings.embedding_model}|{t}".encode()
        ).hexdigest()

    missing = [t for t in texts if key(t) not in cache]

    if missing:
        client = EmbeddingsClient()

        for i in range(0, len(missing), 50):
            batch = missing[i:i + 50]

            for t, v in zip(batch, client.embed_texts(batch)):
                cache[key(t)] = v

            CACHE.write_text(
                json.dumps(cache),
                encoding="utf-8",
            )

    return {
        t: normalise(cache[key(t)])
        for t in texts
    }


def rewrite_queries(queries):
    from src.query_rewriter import QueryRewriter

    cache = (
        json.loads(REWRITE_CACHE.read_text(encoding="utf-8"))
        if REWRITE_CACHE.exists()
        else {}
    )

    def key(query):
        return hashlib.sha256(
            f"rewrite-v1|{settings.llm_model}|{query}".encode()
        ).hexdigest()

    rewriter = None

    for query in queries:
        cache_key = key(query)

        if cache_key not in cache:
            if rewriter is None:
                rewriter = QueryRewriter()

            cache[cache_key] = rewriter.rewrite(query)

            REWRITE_CACHE.write_text(
                json.dumps(cache, indent=2),
                encoding="utf-8",
            )

        print(f"Original: {query}")
        print(f"Rewrite:  {cache[cache_key]}\n")

    return {
        query: cache[key(query)]
        for query in queries
    }


def retrieve(query, chunks, vectors, k, mode, rewritten=None):
    q = vectors[query]
    scored = []

    for chunk in chunks:
        v = vectors[chunk["text"]]

        original_score = sum(
            a * b for a, b in zip(q, v)
        )

        score = original_score

        if mode == "rewrite" and rewritten:
            rq = vectors[rewritten]

            rewritten_score = sum(
                a * b for a, b in zip(rq, v)
            )

            score = (
                0.4 * original_score
                + 0.6 * rewritten_score
            )

        scored.append((score, chunk))

    scored.sort(key=lambda x: -x[0])

    if not scored:
        return []

    if mode in ("graph", "hybrid", "rewrite"):
        if scored[0][0] < settings.default_score_threshold:
            return []

        if mode == "rewrite":
            combined_query = f"{query} {rewritten or query}"
            return hybrid_select(combined_query, scored, k)

        if mode == "hybrid":
            return hybrid_select(query, scored, k)

        return graph_select(query, scored, k)

    return [
        x for x in scored[:k]
        if x[0] >= settings.default_score_threshold
    ]


def evaluate(config, offline=False):
    merge, mode = CONFIGS[config]

    chunks = load_all_chunks(merge_title=merge)

    if mode in ("parent", "expansion"):
        chunks = group_parent_documents(chunks)
        if mode == "parent":
            mode = "hybrid"
        else:
            mode = "rewrite"

    corpora = {
        "clean": chunks,
        "noisy": chunks + DISTRACTORS,
    }

    queries = list(dict.fromkeys(
        q for a, b, _ in QUESTIONS for q in (a, b)
    ))

    texts = [c["text"] for c in corpora["noisy"]]
    texts += queries

    rewrites = {}

    if mode == "rewrite":
        if offline:
            raise ValueError(
                "Query rewriting requires Gemini API access"
            )

        if config == "iter6_expansion":
            rewrites = {
                q: expand_query(q) for q in queries
            }
        else:
            rewrites = rewrite_queries(queries)
        texts += list(rewrites.values())

    if offline:
        object.__setattr__(
            settings,
            "default_score_threshold",
            0.0,
        )

    vectors = embed_all(
        list(dict.fromkeys(texts)),
        offline,
    )

    rows = []

    for corpus, docs in corpora.items():
        for k in KS:
            for qid, (a, b, facts) in enumerate(QUESTIONS):
                for phrasing, query in (
                    ("formal", a),
                    ("shorthand", b),
                ):
                    t0 = time.perf_counter()

                    hits = retrieve(
                        query,
                        docs,
                        vectors,
                        k,
                        mode,
                        rewritten=rewrites.get(query),
                    )

                    ms = (
                        time.perf_counter() - t0
                    ) * 1000

                    context = " ".join(
                        c["text"] for _, c in hits
                    ).lower()

                    found = [
                        f.lower() in context
                        for f in facts
                    ]

                    rows.append({
                        "corpus": corpus,
                        "k": k,
                        "q": qid,
                        "phrasing": phrasing,
                        "multi": len(facts) > 1,
                        "full": float(all(found)),
                        "recall": sum(found) / len(found),
                        "ms": ms,
                        "chars": len(context),
                    })

    return rows, len(chunks)


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def primary(rows):
    """Per-question FER@4 averaged over conditions."""

    out = {}

    for r in rows:
        if r["multi"] and r["k"] == PRIMARY_K:
            out.setdefault(r["q"], []).append(r["full"])

    return {
        q: mean(v)
        for q, v in out.items()
    }


def interval(diffs, n=5000):
    rng = random.Random(0)

    means = sorted(
        mean(rng.choices(diffs, k=len(diffs)))
        for _ in range(n)
    )

    return (
        means[int(0.025 * n)],
        means[int(0.975 * n)],
    )


def section(config, rows, n_chunks):
    score = primary(rows)

    lines = [
        f"\n## Results: {config} ({datetime.now():%Y-%m-%d %H:%M})\n",
        f"Chunks: {n_chunks}. Embedding model: {settings.embedding_model}.\n",
        f"**Primary metric, multi-hop FER@{PRIMARY_K}: {mean(score.values()):.3f}**\n",
        "| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |",
        "|---|---|---|---|---|---|",
    ]

    if config == "iter4_rewrite":
        lines.insert(
            3,
            f"Query rewriting model: {settings.llm_model}.\n",
        )

    for corpus in ("clean", "noisy"):
        for k in KS:
            for ph in ("formal", "shorthand"):
                sel = [
                    r for r in rows
                    if (
                        r["corpus"],
                        r["k"],
                        r["phrasing"],
                    ) == (corpus, k, ph)
                ]

                lines.append(
                    f"| {corpus} | {k} | {ph} | "
                    f"{mean(r['full'] for r in sel if r['multi']):.3f} "
                    f"| {mean(r['recall'] for r in sel):.3f} "
                    f"| {mean(r['chars'] for r in sel):.0f} |"
                )

    lines.append(
        "\nMean selection time "
        "(embedding and rewriting calls not included): "
        f"{mean(r['ms'] for r in rows):.2f} ms."
    )

    base_file = HERE / "results_baseline.json"

    if config != "baseline" and base_file.exists():
        base = primary(
            json.loads(
                base_file.read_text(encoding="utf-8")
            )
        )

        diffs = [
            score[q] - base[q]
            for q in base
        ]

        b = mean(base.values())
        n = mean(score.values())

        lo, hi = interval(diffs)

        rel = (
            f"{(n - b) / b:+.1%}"
            if b
            else "not defined (baseline is 0)"
        )

        ok = (
            bool(b)
            and (n - b) / b >= 0.30
            and lo > 0
        )

        lines += [
            f"\nChange from baseline: {b:.3f} to {n:.3f}, relative change {rel}.",
            f"Paired bootstrap 95% interval of the absolute change: {lo:+.3f} to {hi:+.3f}.",
            f"Acceptance rule (30% or more, and interval above zero): **{'PASS' if ok else 'NOT MET'}**.",
        ]

    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser()

    p.add_argument(
        "--config",
        choices=CONFIGS,
        required=True,
    )

    p.add_argument(
        "--offline",
        action="store_true",
        help="Test the script without writing results",
    )

    args = p.parse_args()

    rows, n_chunks = evaluate(
        args.config,
        args.offline,
    )

    text = section(
        args.config,
        rows,
        n_chunks,
    )

    if args.offline:
        print("OFFLINE TEST: Not comparable to Gemini results.")

    print(text)

    if not args.offline:
        result_file = HERE / f"results_{args.config}.json"

        result_file.write_text(
            json.dumps(rows, indent=2),
            encoding="utf-8",
        )

        with REPORT.open("a", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
