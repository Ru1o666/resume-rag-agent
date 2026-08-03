from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.db.models import QARecord
from app.db.session import get_session
from app.schemas import QARequest, QAResponse
from app.services.agents import SearchQAAgent
from app.services.rag.pipeline import RagPipeline


router = APIRouter()


@router.post("", response_model=QAResponse)
def ask(payload: QARequest, session: Session = Depends(get_session)) -> QAResponse:
    rag_result = RagPipeline(session).answer_question(payload.question, top_k=payload.top_k)
    answer = SearchQAAgent().answer(payload.question, rag_result["contexts"])
    record = QARecord(
        user_id=payload.user_id,
        question=payload.question,
        answer=answer,
        citations_json=rag_result["citations"],
    )
    session.add(record)
    session.commit()
    return QAResponse(answer=answer, citations=rag_result["citations"])
