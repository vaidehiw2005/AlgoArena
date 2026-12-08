from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Topic, User
from app.schemas import TopicCreate, TopicOut
from app.security import get_current_user

router = APIRouter(prefix="/api/topics", tags=["Topics"])


@router.get("/", response_model=list[TopicOut])
def list_topics(db: Session = Depends(get_db)):
    stmt = select(Topic).order_by(Topic.name.asc())
    return db.scalars(stmt).all()


@router.post("/", response_model=TopicOut, status_code=status.HTTP_201_CREATED)
def create_topic(
    payload: TopicCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    topic = Topic(**payload.model_dump())
    db.add(topic)
    try:
        db.commit()
        db.refresh(topic)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Topic with name '{payload.name}' or slug '{payload.slug}' already exists.",
        )
    return topic