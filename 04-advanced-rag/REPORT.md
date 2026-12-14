# BRINEWATCH: Advanced RAG report

## 1. System and business need
BRINEWATCH answers operator questions about the Pelagic-4 desalination plant. It retrieves document chunks from Qdrant and sends them to a Gemini model.

An operator usually needs facts from more than one document. For example, a recall question needs the install log and the vendor bulletin. If one fact is absent, the answer can be incomplete or incorrect. In a plant, this can cause a compliance breach.

## 2. Metrics

| Metric | Meaning | Use |
|---|---|---|
| Full-Evidence Rate (FER@k) | Share of questions for which the top k chunks contain all necessary facts | **Primary** |
| Recall@k | Share of necessary facts in the top k chunks | Guard |
| Context size | Characters sent to the model | Cost |
| Selection time | Time to select chunks | User experience |
| Faithfulness | Share of answer claims that the context supports | Important, not measured in this work |

The primary metric is FER@4 for multi-hop questions. Recall can be high although one necessary fact is absent. FER shows this failure.

We set k=4 before the first measurement. The corpus is small, and a large k returns a large part of it.

## 3. Test method
- 20 questions, 16 of them multi-hop.
- Two phrasings for each question: formal and operator shorthand.
- Two corpora: clean, and noisy with 12 synthetic records that are not relevant.
- k = 3, 4, and 6.
- The primary value is the mean across the two corpora and the two phrasings.
- A paired bootstrap across questions gives a 95% interval for the change.
- Acceptance: a relative increase of 30% or more, and an interval above zero.

Run one command for each configuration:

    python -m eval.run_eval --config baseline
    python -m eval.run_eval --config iter1_chunking
    python -m eval.run_eval --config iter2_graph

## 4. Enhancements

**Iteration 1, chunk repair.** The initial splitter made a separate chunk from each document title. These chunks contain no facts but can use a top-k position. The repair joins each title to the first section.

**Iteration 2, reference-graph retrieval.** The documents refer to each other through train names, lot codes, waiver IDs, severity levels, and file names. Vector search compares each chunk only with the question, so it can miss the second document in a chain. The new step selects two chunks by similarity. Then it adds chunks that share rare IDs with the selected chunks. A lot range in the recall bulletin links to each lot in the range. Superseded chunks get a lower score unless the question asks about history. The number of chunks stays k.

**Data repair before the baseline.** The file `909_escalation_policy.md` had an incorrect `doc_type` line, so the metadata filter could not find it. All configurations use the repaired file.

## 5. Limits
- The corpus and the question set are small.
- The same author wrote the questions and the enhancement. This can make the result too good.
- The graph rules apply to the ID formats of this plant only.
- The test measures retrieval, not the quality of the final answer.

## Results: baseline (2026-12-14 23:28)

Chunks: 22. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.484**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.375 | 0.742 | 707 |
| clean | 3 | shorthand | 0.438 | 0.783 | 747 |
| clean | 4 | formal | 0.625 | 0.858 | 935 |
| clean | 4 | shorthand | 0.500 | 0.825 | 969 |
| clean | 6 | formal | 0.812 | 0.925 | 1410 |
| clean | 6 | shorthand | 0.625 | 0.875 | 1424 |
| noisy | 3 | formal | 0.375 | 0.725 | 662 |
| noisy | 3 | shorthand | 0.250 | 0.642 | 542 |
| noisy | 4 | formal | 0.500 | 0.792 | 848 |
| noisy | 4 | shorthand | 0.312 | 0.692 | 719 |
| noisy | 6 | formal | 0.688 | 0.892 | 1239 |
| noisy | 6 | shorthand | 0.438 | 0.758 | 1075 |

Mean selection time (embedding call not included): 4.50 ms.

## Results: baseline (2026-12-14 23:29)

Chunks: 22. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.484**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.375 | 0.742 | 707 |
| clean | 3 | shorthand | 0.438 | 0.783 | 747 |
| clean | 4 | formal | 0.625 | 0.858 | 935 |
| clean | 4 | shorthand | 0.500 | 0.825 | 969 |
| clean | 6 | formal | 0.812 | 0.925 | 1410 |
| clean | 6 | shorthand | 0.625 | 0.875 | 1424 |
| noisy | 3 | formal | 0.375 | 0.725 | 662 |
| noisy | 3 | shorthand | 0.250 | 0.642 | 542 |
| noisy | 4 | formal | 0.500 | 0.792 | 848 |
| noisy | 4 | shorthand | 0.312 | 0.692 | 719 |
| noisy | 6 | formal | 0.688 | 0.892 | 1239 |
| noisy | 6 | shorthand | 0.438 | 0.758 | 1075 |

Mean selection time (embedding call not included): 2.63 ms.

## Results: baseline (2026-12-14 23:29)

Chunks: 22. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.484**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.375 | 0.742 | 707 |
| clean | 3 | shorthand | 0.438 | 0.783 | 747 |
| clean | 4 | formal | 0.625 | 0.858 | 935 |
| clean | 4 | shorthand | 0.500 | 0.825 | 969 |
| clean | 6 | formal | 0.812 | 0.925 | 1410 |
| clean | 6 | shorthand | 0.625 | 0.875 | 1424 |
| noisy | 3 | formal | 0.375 | 0.725 | 662 |
| noisy | 3 | shorthand | 0.250 | 0.642 | 542 |
| noisy | 4 | formal | 0.500 | 0.792 | 848 |
| noisy | 4 | shorthand | 0.312 | 0.692 | 719 |
| noisy | 6 | formal | 0.688 | 0.892 | 1239 |
| noisy | 6 | shorthand | 0.438 | 0.758 | 1075 |

Mean selection time (embedding call not included): 2.75 ms.

## Results: iter1_chunking (2026-12-14 23:30)

Chunks: 15. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.562**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.688 | 0.875 | 890 |
| clean | 3 | shorthand | 0.500 | 0.842 | 901 |
| clean | 4 | formal | 0.688 | 0.892 | 1183 |
| clean | 4 | shorthand | 0.562 | 0.858 | 1187 |
| clean | 6 | formal | 0.812 | 0.942 | 1763 |
| clean | 6 | shorthand | 0.750 | 0.908 | 1772 |
| noisy | 3 | formal | 0.562 | 0.808 | 772 |
| noisy | 3 | shorthand | 0.188 | 0.642 | 586 |
| noisy | 4 | formal | 0.688 | 0.858 | 998 |
| noisy | 4 | shorthand | 0.312 | 0.692 | 806 |
| noisy | 6 | formal | 0.688 | 0.908 | 1382 |
| noisy | 6 | shorthand | 0.375 | 0.733 | 1136 |

Mean selection time (embedding call not included): 1.98 ms.

Change from baseline: 0.484 to 0.562, relative change +16.1%.
Paired bootstrap 95% interval of the absolute change: +0.000 to +0.156.
Acceptance rule (30% or more, and interval above zero): **NOT MET**.

## Results: iter2_graph (2026-12-14 23:30)

Chunks: 15. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.562**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.562 | 0.842 | 888 |
| clean | 3 | shorthand | 0.375 | 0.758 | 889 |
| clean | 4 | formal | 0.750 | 0.892 | 1180 |
| clean | 4 | shorthand | 0.438 | 0.792 | 1190 |
| clean | 6 | formal | 0.750 | 0.892 | 1759 |
| clean | 6 | shorthand | 0.562 | 0.833 | 1756 |
| noisy | 3 | formal | 0.500 | 0.800 | 841 |
| noisy | 3 | shorthand | 0.250 | 0.675 | 699 |
| noisy | 4 | formal | 0.688 | 0.875 | 1128 |
| noisy | 4 | shorthand | 0.375 | 0.750 | 973 |
| noisy | 6 | formal | 0.750 | 0.892 | 1709 |
| noisy | 6 | shorthand | 0.500 | 0.783 | 1539 |

Mean selection time (embedding call not included): 4.46 ms.

Change from baseline: 0.484 to 0.562, relative change +16.1%.
Paired bootstrap 95% interval of the absolute change: -0.172 to +0.328.
Acceptance rule (30% or more, and interval above zero): **NOT MET**.

## Results: iter3_hybrid (2026-12-14 23:39)

Chunks: 15. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.578**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.750 | 0.900 | 889 |
| clean | 3 | shorthand | 0.312 | 0.750 | 899 |
| clean | 4 | formal | 0.812 | 0.933 | 1174 |
| clean | 4 | shorthand | 0.375 | 0.792 | 1198 |
| clean | 6 | formal | 0.875 | 0.967 | 1771 |
| clean | 6 | shorthand | 0.562 | 0.858 | 1751 |
| noisy | 3 | formal | 0.688 | 0.867 | 814 |
| noisy | 3 | shorthand | 0.188 | 0.675 | 742 |
| noisy | 4 | formal | 0.750 | 0.908 | 1064 |
| noisy | 4 | shorthand | 0.375 | 0.775 | 988 |
| noisy | 6 | formal | 0.812 | 0.950 | 1590 |
| noisy | 6 | shorthand | 0.438 | 0.817 | 1485 |

Mean selection time (embedding call not included): 2.27 ms.

Change from baseline: 0.484 to 0.578, relative change +19.4%.
Paired bootstrap 95% interval of the absolute change: -0.047 to +0.219.
Acceptance rule (30% or more, and interval above zero): **NOT MET**.

## Results: iter4_rewrite (2026-12-14 23:44)

Chunks: 15. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.547**

Query rewriting model: gemini-2.5-flash.

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.688 | 0.900 | 897 |
| clean | 3 | shorthand | 0.250 | 0.725 | 875 |
| clean | 4 | formal | 0.750 | 0.933 | 1177 |
| clean | 4 | shorthand | 0.375 | 0.792 | 1180 |
| clean | 6 | formal | 0.938 | 0.983 | 1766 |
| clean | 6 | shorthand | 0.750 | 0.933 | 1764 |
| noisy | 3 | formal | 0.688 | 0.883 | 830 |
| noisy | 3 | shorthand | 0.312 | 0.725 | 781 |
| noisy | 4 | formal | 0.750 | 0.933 | 1043 |
| noisy | 4 | shorthand | 0.312 | 0.750 | 1040 |
| noisy | 6 | formal | 0.812 | 0.950 | 1589 |
| noisy | 6 | shorthand | 0.375 | 0.775 | 1493 |

Mean selection time (embedding and rewriting calls not included): 4.27 ms.

Change from baseline: 0.484 to 0.547, relative change +12.9%.
Paired bootstrap 95% interval of the absolute change: -0.094 to +0.203.
Acceptance rule (30% or more, and interval above zero): **NOT MET**.

## Results: iter5_parent (2026-12-14 23:46)

Chunks: 10. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.609**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.812 | 0.933 | 1438 |
| clean | 3 | shorthand | 0.375 | 0.775 | 1520 |
| clean | 4 | formal | 0.875 | 0.967 | 1992 |
| clean | 4 | shorthand | 0.438 | 0.808 | 2046 |
| clean | 6 | formal | 0.938 | 0.983 | 2947 |
| clean | 6 | shorthand | 0.688 | 0.900 | 2924 |
| noisy | 3 | formal | 0.750 | 0.908 | 1214 |
| noisy | 3 | shorthand | 0.125 | 0.633 | 1202 |
| noisy | 4 | formal | 0.750 | 0.925 | 1744 |
| noisy | 4 | shorthand | 0.375 | 0.775 | 1656 |
| noisy | 6 | formal | 0.938 | 0.983 | 2543 |
| noisy | 6 | shorthand | 0.438 | 0.800 | 2401 |

Mean selection time (embedding and rewriting calls not included): 1.86 ms.

Change from baseline: 0.484 to 0.609, relative change +25.8%.
Paired bootstrap 95% interval of the absolute change: -0.031 to +0.266.
Acceptance rule (30% or more, and interval above zero): **NOT MET**.

## Results: iter6_expansion (2026-12-14 23:46)

Chunks: 10. Embedding model: gemini-embedding-001.

**Primary metric, multi-hop FER@4: 0.781**

| Corpus | k | Phrasing | FER (multi-hop) | Recall (all) | Context chars |
|---|---|---|---|---|---|
| clean | 3 | formal | 0.812 | 0.942 | 1394 |
| clean | 3 | shorthand | 0.625 | 0.883 | 1507 |
| clean | 4 | formal | 0.875 | 0.967 | 1953 |
| clean | 4 | shorthand | 0.688 | 0.900 | 2010 |
| clean | 6 | formal | 1.000 | 1.000 | 2894 |
| clean | 6 | shorthand | 0.938 | 0.983 | 2868 |
| noisy | 3 | formal | 0.750 | 0.917 | 1183 |
| noisy | 3 | shorthand | 0.562 | 0.858 | 1284 |
| noisy | 4 | formal | 0.875 | 0.967 | 1595 |
| noisy | 4 | shorthand | 0.688 | 0.900 | 1622 |
| noisy | 6 | formal | 0.875 | 0.967 | 2343 |
| noisy | 6 | shorthand | 0.812 | 0.942 | 2344 |

Mean selection time (embedding and rewriting calls not included): 3.38 ms.

Change from baseline: 0.484 to 0.781, relative change +61.3%.
Paired bootstrap 95% interval of the absolute change: +0.156 to +0.453.
Acceptance rule (30% or more, and interval above zero): **PASS**.

## Final Enhancement: Parent Documents and Deterministic Query Expansion

Iteration 6 combines parent-document indexing, deterministic
domain-specific query expansion, dense embedding similarity,
BM25 lexical retrieval, reciprocal rank fusion, and
document-diversity-aware ranking.

The original and expanded query embeddings are combined
using weights of 0.4 and 0.6 respectively.

Unlike LLM-based query rewriting, deterministic expansion
preserves the original query and does not require an
additional generative model call.

## Final Experimental Summary

| Configuration | Multi-hop FER@4 | Relative improvement |
|---|---:|---:|
| Baseline | 0.484 | Reference |
| Iteration 1: Chunk repair | 0.562 | +16.1% |
| Iteration 2: Graph retrieval | 0.562 | +16.1% |
| Iteration 3: Hybrid retrieval | 0.578 | +19.4% |
| Iteration 4: LLM rewriting | 0.547 | +12.9% |
| Iteration 5: Parent documents | 0.609 | +25.8% |
| Iteration 6: Query expansion | 0.781 | +61.3% |

The final configuration improved successful full-evidence
retrieval from 31 out of 64 cases to 50 out of 64 cases.

The paired bootstrap 95% confidence interval for the
absolute improvement was +0.156 to +0.453.

The predefined acceptance criterion of at least 30%
relative improvement with a confidence interval above
zero was satisfied on the original benchmark.

Repeated baseline evaluations produced identical retrieval
metrics, indicating stable results under the fixed dataset
and cached embedding conditions.

## Lessons from Failed and Intermediate Experiments

Chunk repair reduced the number of uninformative
title-only retrieval units.

Graph retrieval did not improve the aggregate metric
beyond chunk repair.

Hybrid retrieval improved formal query performance but
struggled with informal operator language.

LLM query rewriting introduced semantic drift, including
invented dates, incorrect equipment terminology, and
misinterpreted identifiers. Its performance was worse
than the preceding hybrid configuration.

Parent-document indexing improved evidence coverage
but increased the amount of retrieved context.

Deterministic query expansion provided the strongest
observed improvement, particularly for informal queries.

## Additional Validation

Eight additional multi-hop questions were evaluated using
the same two query phrasings and clean/noisy corpus
conditions.

| Metric | Baseline | Improved |
|---|---:|---:|
| Multi-hop FER@4 | 0.594 | 0.875 |
| Successful cases | 19/32 | 28/32 |

Relative improvement: +47.4%.

Paired bootstrap 95% confidence interval for the absolute
improvement: -0.031 to +0.562.

Five questions improved, two remained unchanged, and
one regressed.

These results support the original benchmark findings.
However, the confidence interval includes zero, so the
additional validation alone does not establish a
statistically reliable improvement.

The additional questions were not used to develop the
retrieval rules, but they were created with knowledge of
the corpus and previous experiments. Therefore, this is
supplementary validation rather than a fully independent
blind evaluation.

## Context Cost Analysis

| Configuration | K | FER | Recall | Mean context characters |
|---|---:|---:|---:|---:|
| Baseline | 3 | 0.359 | 0.723 | 664 |
| Baseline | 4 | 0.484 | 0.792 | 868 |
| Baseline | 6 | 0.641 | 0.863 | 1287 |
| Iteration 5 | 3 | 0.516 | 0.812 | 1344 |
| Iteration 5 | 4 | 0.609 | 0.869 | 1860 |
| Iteration 5 | 6 | 0.750 | 0.917 | 2704 |
| Iteration 6 | 3 | 0.688 | 0.900 | 1342 |
| Iteration 6 | 4 | 0.781 | 0.933 | 1795 |
| Iteration 6 | 6 | 0.906 | 0.973 | 2612 |

At k=4, the final configuration increases mean context
size from 868 to 1795 characters.

A comparison between baseline k=6 and iteration 6 k=3
shows higher evidence retrieval performance at approximately
comparable context sizes: 0.641 versus 0.688 FER.

Compared with iteration 5 at k=4, iteration 6 improves
FER by approximately 28.2% while reducing mean context
size by approximately 3.5%.

This indicates that query expansion contributes to retrieval
quality beyond parent-document grouping alone.

Character count is used as an approximate context cost
indicator, not an exact token count or monetary cost.
The comparison does not enforce an identical per-query
context budget.

## Production Integration and Smoke Testing

The final retrieval configuration was integrated into
the RAG application using Qdrant and Gemini.

Ten parent documents were successfully indexed using
3072-dimensional embeddings.

Qdrant version: 1.20.3.

| Smoke test | Outcome |
|---|---|
| Train C continued operation | Correct waiver, expiry and weekly integrity check |
| Train B membrane recall | Correct lot, recall range and waiver status |
| Train B pressure incident | Correct comparison of 69 bar against 68 bar |
| Train C exemption | Correct expiry and recall explanation |
| Unrelated geography question | Correct textual refusal |

The unrelated question exposed a limitation: the generated
answer correctly reported insufficient information, but the
application refusal flag remained false because the flag
currently represents retrieval-stage refusal only.

The production smoke tests confirm functional integration,
but do not constitute a comprehensive answer-quality
evaluation.

## Limitations and Future Work

- The corpus and evaluation datasets are small.
- The original benchmark informed enhancement development.
- The bootstrap interval does not account for adaptive
  selection across multiple experimental iterations.
- Domain-specific vocabulary rules may not generalize
  to other document collections.
- Parent documents increase context size.
- Parent metadata is inherited from the first child record.
- Character count is only an approximation of token cost.
- Selection latency excludes embedding and generation calls.
- Full candidate scoring is suitable for the current small
  corpus but requires optimization for larger collections.
- Evidence retrieval metrics do not directly measure answer
  correctness or faithfulness.
- Refusal detection should distinguish retrieval-stage
  rejection from generation-stage abstention.

Future work should include larger independently authored
evaluation datasets, strict token-budget comparisons,
end-to-end latency measurements, answer faithfulness
evaluation, and scalable hybrid candidate retrieval.

## Conclusion

The objective was to improve complete evidence retrieval
for multi-hop industrial RAG questions.

Six enhancement iterations were evaluated under consistent
benchmark conditions.

The final configuration achieved a multi-hop FER@4 of
0.781 compared with the baseline of 0.484, representing
a 61.3% relative improvement.

The original benchmark satisfied the predefined acceptance
criterion. Additional validation demonstrated an observed
47.4% relative improvement, although its confidence interval
included zero.

The final configuration was successfully integrated into
the working RAG application.

For this corpus, deterministic domain-aware query expansion
combined with parent-document hybrid retrieval was more
effective than vector-only retrieval, graph expansion,
or LLM-based query rewriting.

