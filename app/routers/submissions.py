from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Problem, Submission, User
from app.schemas import SubmissionCreate, SubmissionOut
from app.security import get_current_user

router = APIRouter(prefix="/api/submissions", tags=["Submissions"])


@router.get("/", response_model=list[SubmissionOut])
def list_submissions(
    problem_id: int | None = Query(default=None, description="Filter submissions by problem ID"),
    db: Session = Depends(get_db),
):
    stmt = select(Submission).order_by(Submission.solved_at.desc())
    if problem_id is not None:
        stmt = stmt.where(Submission.problem_id == problem_id)
    return db.scalars(stmt).all()


@router.post("/", response_model=SubmissionOut, status_code=status.HTTP_201_CREATED)
def create_submission(
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    problem = db.get(Problem, payload.problem_id)
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")

    submission = Submission(**payload.model_dump(), user_id=current_user.id)
    db.add(submission)
    db.commit()
    db.refresh(submission)
    return submission