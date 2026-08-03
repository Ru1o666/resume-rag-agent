from datetime import datetime, timezone

from sqlmodel import Session

from app.db.models import AnalysisTask, JobDescription, Resume, TaskStatus
from app.db.session import engine
from app.services.agents import JDParserAgent, MatchAgent, ResumeAnalyzerAgent


def run_analysis_task(task_id: int) -> None:
    with Session(engine) as session:
        task = session.get(AnalysisTask, task_id)
        if task is None:
            return
        try:
            task.status = TaskStatus.processing
            task.updated_at = datetime.now(timezone.utc)
            session.add(task)
            session.commit()

            resume = session.get(Resume, task.resume_id)
            job = session.get(JobDescription, task.job_id)
            if resume is None or job is None:
                raise ValueError("Resume or job description does not exist")

            resume_profile = ResumeAnalyzerAgent().extract_profile(resume.raw_text)
            jd_profile = job.parsed_json or JDParserAgent().parse(job.raw_text)
            result = MatchAgent().match(jd_profile, resume_profile)

            task.score = result["score"]
            task.result_json = result
            task.status = TaskStatus.completed
            task.updated_at = datetime.now(timezone.utc)
            session.add(task)
            session.commit()
        except Exception as exc:  # pragma: no cover - guards background task stability.
            task.status = TaskStatus.failed
            task.error_message = str(exc)
            task.updated_at = datetime.now(timezone.utc)
            session.add(task)
            session.commit()
