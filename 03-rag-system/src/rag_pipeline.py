from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import FieldCondition, Filter, MatchValue
from src.config import settings
from src.embeddings import EmbeddingsClient
from src.llm_client import LLMClient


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
        threshold = score_threshold if score_threshold is not None else settings.default_score_threshold
        query_vector = self.embedder.embed_query(query)
        qdrant_filter = self._build_filter(doc_type=doc_type, department=department, status=status)

        results = self.qdrant.query_points(
            collection_name=settings.qdrant_collection,
            query=query_vector,
            query_filter=qdrant_filter,
            limit=limit,
            score_threshold=threshold,
            with_payload=True,
        )

        chunks: List[RetrievedChunk] = []
        for pt in results.points:
            payload = dict(pt.payload or {})
            chunks.append(
                RetrievedChunk(
                    score=float(pt.score or 0.0),
                    text=str(payload.get("text", "")),
                    payload=payload,
                )
            )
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
