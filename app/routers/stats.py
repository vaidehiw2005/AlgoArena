from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import DifficultyCount, RevisionProblemItem, StatsOverview, TopicStats

router = APIRouter(prefix="/api/stats", tags=["Analytics"])


@router.get("/", response_model=StatsOverview)
def get_stats(db: Session = Depends(get_db)):
    """Computes DSA progress metrics using raw PostgreSQL GROUP BY, JOIN, and COUNT queries."""

    # 1. Overall totals with COUNT
    totals_row = db.execute(
        text(
            """
            SELECT
                (SELECT COUNT(*) FROM problems) AS total_problems,
                (SELECT COUNT(*) FROM submissions) AS total_submissions,
                (SELECT COUNT(*) FROM problems WHERE needs_revision = TRUE) AS revision_due_count
            """
        )
    ).mappings().one()

    # 2. Solved/logged counts grouped by difficulty using LEFT JOIN + GROUP BY + COUNT
    difficulty_rows = db.execute(
        text(
            """
            SELECT
                p.difficulty::text AS difficulty,
                COUNT(DISTINCT p.id) AS problem_count,
                COUNT(s.id) AS submission_count
            FROM problems p
            LEFT JOIN submissions s ON s.problem_id = p.id
            GROUP BY p.difficulty
            ORDER BY p.difficulty ASC
            """
        )
    ).mappings().all()

    # 3. Topic breakdown using multi-table LEFT JOIN + GROUP BY + COUNT
    topic_rows = db.execute(
        text(
            """
            SELECT
                t.id AS topic_id,
                t.name AS topic_name,
                t.slug AS topic_slug,
                COUNT(DISTINCT p.id) AS problem_count,
                COUNT(s.id) AS submission_count
            FROM topics t
            LEFT JOIN problems p ON p.topic_id = t.id
            LEFT JOIN submissions s ON s.problem_id = p.id
            GROUP BY t.id, t.name, t.slug
            ORDER BY problem_count DESC, t.name ASC
            """
        )
    ).mappings().all()

    # 4. Problems flagged for revision joined with their topic name
    revision_rows = db.execute(
        text(
            """
            SELECT
                p.id,
                p.title,
                p.slug,
                p.difficulty::text AS difficulty,
                t.name AS topic_name,
                p.solution_path
            FROM problems p
            INNER JOIN topics t ON t.id = p.topic_id
            WHERE p.needs_revision = :needs_rev
            ORDER BY p.id ASC
            """
        ),
        {"needs_rev": True},
    ).mappings().all()

    return StatsOverview(
        total_problems=totals_row["total_problems"],
        total_submissions=totals_row["total_submissions"],
        revision_due_count=totals_row["revision_due_count"],
        by_difficulty=[DifficultyCount(**row) for row in difficulty_rows],
        by_topic=[TopicStats(**row) for row in topic_rows],
        problems_due_for_revision=[RevisionProblemItem(**row) for row in revision_rows],
    )