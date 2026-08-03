from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from app.db.models import Resume
from app.db.session import get_session
from app.schemas import ResumeCreate, ResumeRead
from app.services.agents import ResumeAnalyzerAgent
from app.services.rag.pipeline import RagPipeline


router = APIRouter()


@router.post("", response_model=ResumeRead)
def create_resume(payload: ResumeCreate, session: Session = Depends(get_session)) -> Resume:
    profile = ResumeAnalyzerAgent().extract_profile(payload.raw_text)
    resume = Resume(
        title=payload.title,
        raw_text=payload.raw_text,
        skills=", ".join(profile["skills"]),
        years_of_experience=profile["years_of_experience"],
    )
    session.add(resume)
    session.commit()
    session.refresh(resume)

    RagPipeline(session).index_resume(resume)
    return resume


@router.get("", response_model=list[ResumeRead])
def list_resumes(session: Session = Depends(get_session)) -> list[Resume]:
    return list(session.exec(select(Resume).order_by(Resume.created_at.desc())).all())
