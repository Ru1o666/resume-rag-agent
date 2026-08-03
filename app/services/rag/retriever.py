from dataclasses import dataclass
from typing import Any

from rank_bm25 import BM25Okapi

from app.services.rag.embeddings import HashEmbeddingFunction


@dataclass
class RetrievedChunk:
    content: str
    source_type: str
    source_id: int
    vector_id: str
    score: float
    meta: dict[str, Any]


class HybridRetriever:
    def __init__(self, embedding_function: HashEmbeddingFunction | None = None) -> None:
        self.embedding_function = embedding_function or HashEmbeddingFunction()

    def retrieve(
        self,
        query: str,
        chunks: list[dict[str, Any]],
        top_k: int = 5,
    ) -> list[RetrievedChunk]:
        if not chunks:
            return []

        expanded_queries = self._expand_query(query)
        bm25_scores = self._bm25(expanded_queries, chunks)
        vector_scores = self._vector(expanded_queries, chunks)
        fused = self._reciprocal_rank_fusion(bm25_scores, vector_scores)

        ranked = sorted(fused.items(), key=lambda item: item[1], reverse=True)[:top_k]
        return [
            RetrievedChunk(
                content=chunks[index]["content"],
                source_type=chunks[index]["source_type"],
                source_id=chunks[index]["source_id"],
                vector_id=chunks[index]["vector_id"],
                score=round(score, 5),
                meta=chunks[index].get("meta", {}),
            )
            for index, score in ranked
        ]

    def _expand_query(self, query: str) -> list[str]:
        hyde = f"候选简历或岗位知识中可能包含以下回答依据：{query}"
        keyword = " ".join(query.replace("，", " ").replace("？", " ").split())
        return [query, hyde, keyword]

    def _bm25(self, queries: list[str], chunks: list[dict[str, Any]]) -> dict[int, float]:
        tokenized = [chunk["content"].lower().split() for chunk in chunks]
        bm25 = BM25Okapi(tokenized)
        scores = [0.0] * len(chunks)
        for query in queries:
            query_scores = bm25.get_scores(query.lower().split())
            scores = [max(old, float(new)) for old, new in zip(scores, query_scores)]
        return {index: score for index, score in enumerate(scores)}

    def _vector(self, queries: list[str], chunks: list[dict[str, Any]]) -> dict[int, float]:
        chunk_vectors = [self.embedding_function.embed(chunk["content"]) for chunk in chunks]
        query_vectors = [self.embedding_function.embed(query) for query in queries]
        scores: dict[int, float] = {}
        for index, chunk_vector in enumerate(chunk_vectors):
            scores[index] = max(
                self._cosine(query_vector, chunk_vector) for query_vector in query_vectors
            )
        return scores

    def _cosine(self, left: list[float], right: list[float]) -> float:
        return sum(a * b for a, b in zip(left, right))

    def _reciprocal_rank_fusion(
        self,
        bm25_scores: dict[int, float],
        vector_scores: dict[int, float],
        k: int = 60,
    ) -> dict[int, float]:
        fused: dict[int, float] = {}
        for score_map in [bm25_scores, vector_scores]:
            ranked_ids = [
                index
                for index, _ in sorted(score_map.items(), key=lambda item: item[1], reverse=True)
            ]
            for rank, index in enumerate(ranked_ids, start=1):
                fused[index] = fused.get(index, 0.0) + 1.0 / (k + rank)
        return fused
