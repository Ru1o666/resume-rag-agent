from pathlib import Path
from typing import Any

import chromadb

from app.core.config import settings
from app.services.rag.embeddings import HashEmbeddingFunction


class ChromaVectorStore:
    def __init__(self) -> None:
        Path(settings.chroma_persist_dir).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
        self.collection = self.client.get_or_create_collection(
            name=settings.chroma_collection,
            embedding_function=HashEmbeddingFunction(),
        )

    def upsert(self, ids: list[str], documents: list[str], metadatas: list[dict[str, Any]]) -> None:
        if not ids:
            return
        self.collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

    def query(self, text: str, top_k: int) -> list[dict[str, Any]]:
        result = self.collection.query(query_texts=[text], n_results=top_k)
        docs = result.get("documents", [[]])[0]
        ids = result.get("ids", [[]])[0]
        metadatas = result.get("metadatas", [[]])[0]
        distances = result.get("distances", [[]])[0]
        return [
            {
                "vector_id": vector_id,
                "content": doc,
                "meta": metadata or {},
                "distance": distance,
            }
            for vector_id, doc, metadata, distance in zip(ids, docs, metadatas, distances)
        ]
