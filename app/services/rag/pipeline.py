from sqlmodel import Session, select
import logging

from app.db.models import JobDescription, KnowledgeChunk, Resume
from app.services.rag.chunking import chunk_text
from app.services.rag.retriever import HybridRetriever
from app.services.rag.vector_store import ChromaVectorStore


logger = logging.getLogger(__name__)


class RagPipeline:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.retriever = HybridRetriever()
        try:
            self.vector_store: ChromaVectorStore | None = ChromaVectorStore()
        except Exception as exc:
            logger.warning("ChromaDB is unavailable, falling back to SQL chunks: %s", exc)
            self.vector_store = None

    def index_resume(self, resume: Resume) -> None:
        self._index_source(
            source_type="resume",
            source_id=resume.id or 0,
            text=resume.raw_text,
            resume_id=resume.id,
            job_id=None,
        )

    def index_job(self, job: JobDescription) -> None:
        self._index_source(
            source_type="job",
            source_id=job.id or 0,
            text=job.raw_text,
            resume_id=None,
            job_id=job.id,
        )

    def answer_question(self, question: str, top_k: int = 5) -> dict[str, object]:
        chunks = [
            {
                "content": chunk.content,
                "source_type": chunk.source_type,
                "source_id": chunk.source_id,
                "vector_id": chunk.vector_id,
                "meta": chunk.meta_json,
            }
            for chunk in self.session.exec(select(KnowledgeChunk)).all()
        ]
        retrieved = self.retriever.retrieve(question, chunks, top_k=top_k)
        return {
            "contexts": [item.content for item in retrieved],
            "citations": [
                {
                    "source_type": item.source_type,
                    "source_id": item.source_id,
                    "vector_id": item.vector_id,
                    "score": item.score,
                    "meta": item.meta,
                }
                for item in retrieved
            ],
        }

    def _index_source(
        self,
        source_type: str,
        source_id: int,
        text: str,
        resume_id: int | None,
        job_id: int | None,
    ) -> None:
        chunks = chunk_text(text)
        ids: list[str] = []
        docs: list[str] = []
        metadatas: list[dict[str, object]] = []

        for index, content in enumerate(chunks):
            vector_id = f"{source_type}:{source_id}:{index}"
            meta = {"source_type": source_type, "source_id": source_id, "chunk_index": index}
            knowledge_chunk = KnowledgeChunk(
                source_type=source_type,
                source_id=source_id,
                resume_id=resume_id,
                job_id=job_id,
                chunk_index=index,
                content=content,
                vector_id=vector_id,
                meta_json=meta,
            )
            self.session.add(knowledge_chunk)
            ids.append(vector_id)
            docs.append(content)
            metadatas.append(meta)

        self.session.commit()
        if self.vector_store is None:
            return
        try:
            self.vector_store.upsert(ids=ids, documents=docs, metadatas=metadatas)
        except Exception as exc:
            logger.warning("ChromaDB upsert failed, SQL chunks are still available: %s", exc)
