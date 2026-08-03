from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db.models import JobDescription
from app.db.session import get_session
from app.schemas import JobCreate, JobRead
from app.services.agents import JDParserAgent
from app.services.rag.pipeline import RagPipeline


router = APIRouter()


@router.post("", response_model=JobRead)
def create_job(payload: JobCreate, session: Session = Depends(get_session)) -> JobDescription:
    parsed = JDParserAgent().parse(payload.raw_text)
    job = JobDescription(
        title=payload.title,
        company=payload.company,
        raw_text=payload.raw_text,
        parsed_json=parsed,
    )
    session.add(job)
    session.commit()
    session.refresh(job)

    RagPipeline(session).index_job(job)
    return job


@router.get("", response_model=list[JobRead])
def list_jobs(session: Session = Depends(get_session)) -> list[JobDescription]:
    return list(session.exec(select(JobDescription).order_by(JobDescription.created_at.desc())).all())
