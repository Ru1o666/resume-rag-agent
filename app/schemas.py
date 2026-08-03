from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from app.db.models import TaskStatus


class ResumeCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    raw_text: str = Field(min_length=20)


class ResumeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    skills: str
    years_of_experience: float
    created_at: datetime


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    company: str = ""
    raw_text: str = Field(min_length=20)


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company: str
    parsed_json: dict[str, Any]
    created_at: datetime


class AnalysisTaskCreate(BaseModel):
    resume_id: int
    job_id: int


class AnalysisTaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resume_id: int
    job_id: int
    status: TaskStatus
    score: float | None
    result_json: dict[str, Any]
    error_message: str
    created_at: datetime
    updated_at: datetime


class QARequest(BaseModel):
    question: str = Field(min_length=2)
    user_id: int | None = None
    top_k: int = Field(default=5, ge=1, le=20)


class QAResponse(BaseModel):
    answer: str
    citations: list[dict[str, Any]]
