from typing import List
from google import genai
from src.config import settings


class EmbeddingsClient:
    # small wrapper so ingestion and retrieval share the same embedding client
    def __init__(self, model: str | None = None) -> None:
        if not settings.gemini_api_key:
            raise ValueError("missing GEMINI_API_KEY in .env, add it before running")
        self.model = model or settings.embedding_model
        self.client = genai.Client(api_key=settings.gemini_api_key)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        # send chunks together in one call instead of looping one by one
        response = self.client.models.embed_content(
            model=self.model,
            contents=texts,
        )
        return [emb.values for emb in response.embeddings]

    def embed_query(self, query: str) -> List[float]:
        return self.embed_texts([query])[0]
