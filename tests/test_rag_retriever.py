from app.services.rag.retriever import HybridRetriever


def test_hybrid_retriever_returns_relevant_chunk() -> None:
    chunks = [
        {
            "content": "FastAPI SQLModel MySQL backend service for resume analysis",
            "source_type": "resume",
            "source_id": 1,
            "vector_id": "resume:1:0",
            "meta": {},
        },
        {
            "content": "Brand marketing campaign and offline event planning",
            "source_type": "job",
            "source_id": 2,
            "vector_id": "job:2:0",
            "meta": {},
        },
    ]

    result = HybridRetriever().retrieve("FastAPI MySQL resume", chunks, top_k=1)

    assert result[0].vector_id == "resume:1:0"
