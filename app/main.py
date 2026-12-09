from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from app import models  # noqa: F401
from app.config import settings
from app.database import Base, engine, get_db
from app.routers import auth, problems, stats, submissions, topics


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description="Coding Problem Bank & DSA Submission Tracker",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(topics.router)
app.include_router(problems.router)
app.include_router(submissions.router)
app.include_router(stats.router)


@app.get("/health", tags=["System"])
def health_check(db: Session = Depends(get_db)):
    """Verifies that the FastAPI server and PostgreSQL connection pool are healthy."""
    try:
        result = db.execute(text("SELECT 1")).scalar()
        return {
            "status": "healthy",
            "app": settings.app_name,
            "database": "connected" if result == 1 else "unexpected_response",
        }
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {exc}",
        )