from datetime import datetime, timezone
from enum import Enum
from typing import Any

from sqlalchemy import JSON, Column
from sqlmodel import Field, Relationship, SQLModel


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class TaskStatus(str, Enum):
    created = "created"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True, max_length=255)
    password_hash: str = Field(max_length=255)
    created_at: datetime = Field(default_factory=now_utc)

    resumes: list["Resume"] = Relationship(back_populates="user")
    jobs: list["JobDescription"] = Relationship(back_populates="user")


class Resume(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(default=None, foreign_key="user.id", index=True)
    title: str = Field(max_length=120)
    raw_text: str
    skills: str = Field(default="")
    years_of_experience: float = Field(default=0)
    created_at: datetime = Field(default_factory=now_utc)
    updated_at: datetime = Field(default_factory=now_utc)

    user: User | None = Relationship(back_populates="resumes")
    tasks: list["AnalysisTask"] = Relationship(back_populates="resume")
    chunks: list["KnowledgeChunk"] = Relationship(back_populates="resume")


class JobDescription(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(default=None, foreign_key="user.id", index=True)
    title: str = Field(max_length=120)
    company: str = Field(default="", max_length=120)
    raw_text: str
    parsed_json: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=now_utc)

    user: User | None = Relationship(back_populates="jobs")
    tasks: list["AnalysisTask"] = Relationship(back_populates="job")
    chunks: list["KnowledgeChunk"] = Relationship(back_populates="job")


class AnalysisTask(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    resume_id: int = Field(foreign_key="resume.id", index=True)
    job_id: int = Field(foreign_key="jobdescription.id", index=True)
    status: TaskStatus = Field(default=TaskStatus.created, index=True)
    score: float | None = None
    result_json: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    error_message: str = Field(default="")
    created_at: datetime = Field(default_factory=now_utc)
    updated_at: datetime = Field(default_factory=now_utc)

    resume: Resume | None = Relationship(back_populates="tasks")
    job: JobDescription | None = Relationship(back_populates="tasks")


class KnowledgeChunk(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    source_type: str = Field(index=True, max_length=32)
    source_id: int = Field(index=True)
    resume_id: int | None = Field(default=None, foreign_key="resume.id", index=True)
    job_id: int | None = Field(default=None, foreign_key="jobdescription.id", index=True)
    chunk_index: int
    content: str
    vector_id: str = Field(index=True, max_length=128)
    meta_json: dict[str, Any] = Field(default_factory=dict, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=now_utc)

    resume: Resume | None = Relationship(back_populates="chunks")
    job: JobDescription | None = Relationship(back_populates="chunks")


class QARecord(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int | None = Field(default=None, foreign_key="user.id", index=True)
    question: str
    answer: str
    citations_json: list[dict[str, Any]] = Field(
        default_factory=list, sa_column=Column(JSON)
    )
    created_at: datetime = Field(default_factory=now_utc)
