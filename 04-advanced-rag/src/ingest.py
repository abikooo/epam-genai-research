import json
import uuid
from pathlib import Path
from typing import Any, Dict, List
import yaml
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams
from src.config import settings
from src.embeddings import EmbeddingsClient
from src.parent_retrieval import group_parent_documents

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def parse_markdown_file(path: Path, merge_title: bool = True) -> List[Dict[str, Any]]:
    # utf-8-sig strips the bom powershell sometimes adds when writing files
    raw = path.read_text(encoding="utf-8-sig").lstrip("\ufeff")
    meta: Dict[str, Any] = {}
    body = raw

    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) == 3:
            meta = yaml.safe_load(parts[1]) or {}
            body = parts[2].strip()

    # split by ## sections so each chunk stays focused on one topic
    sections = [s.strip() for s in body.split("\n## ") if s.strip()]
    texts = [s if i == 0 else f"## {s}" for i, s in enumerate(sections)]
    # a title with no content wastes a top-k slot, so join it to the next section
    if merge_title and len(texts) > 1 and texts[0].startswith("# ") and "\n" not in texts[0]:
        texts[:2] = [f"{texts[0]}\n\n{texts[1]}"]
    chunks: List[Dict[str, Any]] = []
    for sec_text in texts:
        header_prefix = (
            f"[{path.name} | doc_id={meta.get('doc_id', '')} | "
            f"type={meta.get('doc_type', '')} | status={meta.get('status', '')}]\n"
        )
        chunks.append({
            "text": header_prefix + sec_text,
            "file_name": path.name,
            "doc_id": str(meta.get("doc_id", "")),
            "doc_type": str(meta.get("doc_type", "")),
            "department": str(meta.get("department", "")),
            "subsystem": str(meta.get("subsystem", "")),
            "date": str(meta.get("date", "")),
            "version": str(meta.get("version", "")),
            "status": str(meta.get("status", "")),
            "severity": str(meta.get("severity", "")),
        })
    return chunks


def parse_json_file(path: Path) -> List[Dict[str, Any]]:
    raw = path.read_text(encoding="utf-8-sig").lstrip("\ufeff")
    records = json.loads(raw)
    chunks: List[Dict[str, Any]] = []
    # turn each json log record into readable lines so embeddings pick up fields nicely
    for rec in records:
        formatted_lines = [f"{k}: {v}" for k, v in rec.items() if v != ""]
        text_block = f"[{path.name}]\n" + "\n".join(formatted_lines)
        chunks.append({
            "text": text_block,
            "file_name": path.name,
            "doc_id": str(rec.get("doc_id", "")),
            "doc_type": str(rec.get("doc_type", "")),
            "department": str(rec.get("department", "")),
            "subsystem": str(rec.get("subsystem", "")),
            "date": str(rec.get("date", "")),
            "version": str(rec.get("version", "")),
            "status": str(rec.get("status", "")),
            "severity": str(rec.get("severity", "")),
        })
    return chunks


def load_all_chunks(data_dir: Path = DATA_DIR, merge_title: bool = True) -> List[Dict[str, Any]]:
    all_chunks: List[Dict[str, Any]] = []
    for file_path in sorted(data_dir.iterdir()):
        if file_path.suffix == ".md":
            all_chunks.extend(parse_markdown_file(file_path, merge_title))
        elif file_path.suffix == ".json":
            all_chunks.extend(parse_json_file(file_path))
    return all_chunks


def ingest() -> None:
    chunks = load_all_chunks()
    if settings.retrieval_mode == "expansion":
        chunks = group_parent_documents(chunks)
    if not chunks:
        raise RuntimeError(f"no documents found in {DATA_DIR}")

    embedder = EmbeddingsClient()
    vectors = embedder.embed_texts([c["text"] for c in chunks])
    vector_size = len(vectors[0])

    # check_compatibility=False avoids noise between local qdrant version and client
    client = QdrantClient(url=settings.qdrant_url, check_compatibility=False)
    client.recreate_collection(
        collection_name=settings.qdrant_collection,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
    )

    points = [
        PointStruct(
            id=str(uuid.uuid4()),
            vector=vec,
            payload=chunk,
        )
        for chunk, vec in zip(chunks, vectors)
    ]
    client.upsert(collection_name=settings.qdrant_collection, points=points)
    print(f"ingested {len(points)} chunks into '{settings.qdrant_collection}' (dim={vector_size})")


if __name__ == "__main__":
    ingest()
