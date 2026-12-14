from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchValue
from src.config import settings
from src.embeddings import EmbeddingsClient
from src.llm_client import LLMClient
from src.graph_retrieval import graph_select
from src.hybrid_retrieval import hybrid_select
from src.query_expansion import expand_query


@dataclass
class RetrievedChunk:
    score: float
    text: str
    payload: Dict[str, Any]


@dataclass
class RAGResult:
    query: str
    answer: str
    refused: bool
    chunks: List[RetrievedChunk]


class RAGPipeline:
    # ties together query embedding, filtered qdrant lookup, and grounded generation
    def __init__(self) -> None:
        self.embedder = EmbeddingsClient()
        self.llm = LLMClient()
        self.qdrant = QdrantClient(url=settings.qdrant_url, check_compatibility=False)

    def _build_filter(
        self,
        doc_type: Optional[str] = None,
        department: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Optional[Filter]:
        conditions: List[FieldCondition] = []
        if doc_type and doc_type != "all":
            conditions.append(FieldCondition(key="doc_type", match=MatchValue(value=doc_type)))
        if department and department != "all":
            conditions.append(FieldCondition(key="department", match=MatchValue(value=department)))
        if status and status != "all":
            conditions.append(FieldCondition(key="status", match=MatchValue(value=status)))
        return Filter(must=conditions) if conditions else None

    def retrieve(
        self,
        query: str,
        top_k: int | None = None,
        score_threshold: float | None = None,
        doc_type: Optional[str] = None,
        department: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[RetrievedChunk]:

        limit = top_k if top_k is not None else settings.top_k

        threshold = (
            score_threshold
            if score_threshold is not None
            else settings.default_score_threshold
        )

        if limit <= 0:
            return []

        mode = settings.retrieval_mode

        qdrant_filter = self._build_filter(
            doc_type=doc_type,
            department=department,
            status=status,
        )

        if mode == "expansion":
            expanded = expand_query(query)

            original_vector, expanded_vector = (
                self.embedder.embed_texts([query, expanded])
            )

            records = []
            offset = None

            while True:
                batch, offset = self.qdrant.scroll(
                    collection_name=settings.qdrant_collection,
                    scroll_filter=qdrant_filter,
                    limit=100,
                    offset=offset,
                    with_payload=True,
                    with_vectors=True,
                )

                records.extend(batch)

                if offset is None:
                    break

            def cosine(a, b):
                import math

                na = math.sqrt(sum(x * x for x in a)) or 1.0
                nb = math.sqrt(sum(x * x for x in b)) or 1.0

                return sum(
                    x * y for x, y in zip(a, b)
                ) / (na * nb)

            scored = []

            for record in records:
                payload = dict(record.payload or {})
                vector = record.vector

                if not isinstance(vector, list):
                    continue

                score = (
                    0.4 * cosine(original_vector, vector)
                    + 0.6 * cosine(expanded_vector, vector)
                )

                scored.append((score, payload))

            scored.sort(key=lambda x: -x[0])

            if not scored or scored[0][0] < threshold:
                return []

            selected = hybrid_select(
                f"{query} {expanded}",
                scored,
                limit,
            )

            return [
                RetrievedChunk(
                    score=score,
                    text=str(payload.get("text", "")),
                    payload=payload,
                )
                for score, payload in selected
            ]

        query_vector = self.embedder.embed_query(query)

        results = self.qdrant.query_points(
            collection_name=settings.qdrant_collection,
            query=query_vector,
            query_filter=qdrant_filter,
            limit=1000 if mode == "graph" else limit,
            score_threshold=None if mode == "graph" else threshold,
            with_payload=True,
        )

        chunks = []

        for point in results.points:
            payload = dict(point.payload or {})

            chunks.append(
                RetrievedChunk(
                    score=float(point.score or 0.0),
                    text=str(payload.get("text", "")),
                    payload=payload,
                )
            )

        if mode == "graph":
            if not chunks or max(c.score for c in chunks) < threshold:
                return []

            by_id = {id(c.payload): c for c in chunks}

            picked = graph_select(
                query,
                [(c.score, c.payload) for c in chunks],
                limit,
            )

            return [
                by_id[id(payload)]
                for _, payload in picked
            ]

        return chunks

    def ask(
        self,
        query: str,
        top_k: int | None = None,
        score_threshold: float | None = None,
        doc_type: Optional[str] = None,
        department: Optional[str] = None,
        status: Optional[str] = None,
        temperature: float = 0.1,
    ) -> RAGResult:
        chunks = self.retrieve(
            query=query,
            top_k=top_k,
            score_threshold=score_threshold,
            doc_type=doc_type,
            department=department,
            status=status,
        )

        # bail out early if nothing passes threshold instead of letting it guess
        if not chunks:
            return RAGResult(
                query=query,
                answer=(
                    "not enough matching info in pelagic-4 records above the current similarity threshold. "
                    "try lowering the threshold or checking a different question."
                ),
                refused=True,
                chunks=[],
            )

        context_parts = [
            f"[Source {i + 1} | file={c.payload.get('file_name', 'unknown')} | "
            f"status={c.payload.get('status', '')} | score={c.score:.3f}]\n{c.text}"
            for i, c in enumerate(chunks)
        ]
        context_block = "\n\n---\n\n".join(context_parts)
        answer = self.llm.generate_answer(query=query, context_block=context_block, temperature=temperature)
        return RAGResult(query=query, answer=answer, refused=False, chunks=chunks)
