import os
from dataclasses import dataclass
from dotenv import load_dotenv

# load .env first so os.getenv sees local keys
load_dotenv()


@dataclass(frozen=True)
class Settings:
    # using gemini via google ai studio instead of epam dial
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    embedding_model: str = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    llm_model: str = os.getenv("GEMINI_LLM_MODEL", "gemini-2.5-flash")

    qdrant_url: str = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_collection: str = os.getenv("QDRANT_COLLECTION", "brinewatch_docs")

    # 6 chunks worked okay for basic queries, bumping higher helps multi-hop questions
    top_k: int = 4
    default_score_threshold: float = 0.35
    # "graph" or "vector" (the original behaviour)
    retrieval_mode: str = os.getenv("RETRIEVAL_MODE", "expansion")


settings = Settings()
