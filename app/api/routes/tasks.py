from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlmodel import Session, select

from app.db.models import AnalysisTask
from app.db.session import get_session
from app.schemas import AnalysisTaskCreate, AnalysisTaskRead
from app.services.workflow import run_analysis_task


router = APIRouter()


@router.post("", response_model=AnalysisTaskRead)
def create_task(
    payload: AnalysisTaskCreate,
    background_tasks: BackgroundTasks,
    session: Session = Depends(get_session),
) -> AnalysisTask:
    task = AnalysisTask(resume_id=payload.resume_id, job_id=payload.job_id)
    session.add(task)
    session.commit()
    session.refresh(task)

    background_tasks.add_task(run_analysis_task, task.id)
    return task


@router.get("/{task_id}", response_model=AnalysisTaskRead)
def get_task(task_id: int, session: Session = Depends(get_session)) -> AnalysisTask:
    task = session.get(AnalysisTask, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Analysis task not found")
    return task


@router.get("", response_model=list[AnalysisTaskRead])
def list_tasks(session: Session = Depends(get_session)) -> list[AnalysisTask]:
    return list(session.exec(select(AnalysisTask).order_by(AnalysisTask.created_at.desc())).all())
