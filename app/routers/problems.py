from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select 
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import DifficultyLevel, Problem, Topic, User
from app.schemas import ProblemCreate, ProblemOut, ProblemUpdate
from app.security import get_current_user

router = APIRouter(prefix="/api/problems", tags=["Problems"])


@router.get("/", response_model=list[ProblemOut])
def list_problems(
    topic: str | None = Query(default=None, description="Filter by topic slug (e.g., arrays, graphs)"),
    difficulty: DifficultyLevel | None = Query(default=None, description="Filter by easy, medium, or hard"),
    needs_revision: bool | None = Query(default=None, description="Filter problems flagged for revision"),
    search: str | None = Query(default=None, description="Case-insensitive title search"),
    db: Session = Depends(get_db),
):
    stmt = select(Problem).options(joinedload(Problem.topic)).order_by(Problem.id.asc())

    if topic:
        stmt = stmt.join(Problem.topic).where(Topic.slug == topic.lower())
    if difficulty:
        stmt = stmt.where(Problem.difficulty == difficulty)
    if needs_revision is not None:
        stmt = stmt.where(Problem.needs_revision == needs_revision)
    if search:
        stmt = stmt.where(Problem.title.ilike(f"%{search}%"))

    return db.scalars(stmt).unique().all()


@router.get("/{problem_id}", response_model=ProblemOut)
def get_problem(problem_id: int, db: Session = Depends(get_db)):
    stmt = select(Problem).options(joinedload(Problem.topic)).where(Problem.id == problem_id)
    problem = db.scalars(stmt).first()
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")
    return problem


@router.post("/", response_model=ProblemOut, status_code=status.HTTP_201_CREATED)
def create_problem(
    payload: ProblemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    topic = db.get(Topic, payload.topic_id)
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referenced topic_id does not exist.")

    problem = Problem(**payload.model_dump())
    db.add(problem)
    try:
        db.commit()
        db.refresh(problem)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Problem with title '{payload.title}' or slug '{payload.slug}' already exists.",
        )

    stmt = select(Problem).options(joinedload(Problem.topic)).where(Problem.id == problem.id)
    return db.scalars(stmt).one()


@router.patch("/{problem_id}", response_model=ProblemOut)
def update_problem(
    problem_id: int,
    payload: ProblemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")

    update_data = payload.model_dump(exclude_unset=True)
    if "topic_id" in update_data and not db.get(Topic, update_data["topic_id"]):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referenced topic_id does not exist.")

    for field, value in update_data.items():
        setattr(problem, field, value)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Update violates unique constraint.")

    stmt = select(Problem).options(joinedload(Problem.topic)).where(Problem.id == problem.id)
    return db.scalars(stmt).one()


@router.delete("/{problem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_problem(
    problem_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    problem = db.get(Problem, problem_id)
    if not problem:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Problem not found.")
    db.delete(problem)
    db.commit()
