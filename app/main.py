from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import health, jobs, qa, resumes, tasks
from app.core.config import settings
from app.db.session import init_db

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIST_DIR = BASE_DIR / "frontend" / "dist"
FRONTEND_INDEX = FRONTEND_DIST_DIR / "index.html"
FRONTEND_ASSETS_DIR = FRONTEND_DIST_DIR / "assets"


def create_app() -> FastAPI:
    api = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        description="RAG multi-agent resume optimizer backend.",
    )

    @api.on_event("startup")
    def on_startup() -> None:
        init_db()

    api.include_router(health.router, prefix="/api")
    api.include_router(resumes.router, prefix="/api/resumes", tags=["resumes"])
    api.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
    api.include_router(tasks.router, prefix="/api/tasks", tags=["tasks"])
    api.include_router(qa.router, prefix="/api/qa", tags=["qa"])

    if FRONTEND_ASSETS_DIR.exists():
        api.mount(
            "/assets",
            StaticFiles(directory=FRONTEND_ASSETS_DIR),
            name="frontend-assets",
        )

    @api.get("/", include_in_schema=False)
    def frontend_index():
        if FRONTEND_INDEX.exists():
            return FileResponse(FRONTEND_INDEX)
        return JSONResponse(
            {
                "message": "Backend is running. Build the frontend or visit /docs for API documentation.",
                "docs": "/docs",
                "health": "/api/health",
            }
        )

    return api


app = create_app()
