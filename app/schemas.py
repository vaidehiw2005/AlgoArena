from datetime import datetime
from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models import DifficultyLevel


# --- Auth & User Schemas ---
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, pattern=r"^[a-zA-Z0-9_]+$", examples=["vaidehi"])
    email: EmailStr = Field(..., examples=["vaidehi@algoarena.dev"])
    password: str = Field(..., min_length=8, max_length=128, examples=["StrongPass123"])


class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# --- Topic Schemas ---
class TopicBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, examples=["Arrays & Hashing"])
    slug: str = Field(..., min_length=2, max_length=100, pattern=r"^[a-z0-9-]+$", examples=["arrays"])
    description: str | None = Field(default=None, examples=["Contiguous memory structures and hash maps"])


class TopicCreate(TopicBase):
    pass


class TopicOut(TopicBase):
    id: int
    model_config = ConfigDict(from_attributes=True)


# --- Problem Schemas ---
class ProblemBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=200, examples=["Two Sum"])
    slug: str = Field(..., min_length=2, max_length=200, pattern=r"^[a-z0-9-]+$", examples=["two-sum"])
    difficulty: DifficultyLevel = Field(..., examples=["easy"])
    platform_url: str | None = Field(default=None, examples=["https://leetcode.com/problems/two-sum/"])
    solution_path: str | None = Field(default=None, examples=["dsa-solutions/arrays/two_sum.cpp"])
    needs_revision: bool = Field(default=False)
    topic_id: int = Field(..., gt=0, examples=[1])


class ProblemCreate(ProblemBase):
    pass


class ProblemUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=200)
    difficulty: DifficultyLevel | None = None
    platform_url: str | None = None
    solution_path: str | None = None
    needs_revision: bool | None = None
    topic_id: int | None = Field(default=None, gt=0)


class ProblemOut(ProblemBase):
    id: int
    created_at: datetime
    topic: TopicOut
    model_config = ConfigDict(from_attributes=True)


# --- Submission Schemas ---
class SubmissionBase(BaseModel):
    problem_id: int = Field(..., gt=0, examples=[1])
    language: str = Field(default="C++", min_length=1, max_length=30, examples=["C++"])
    time_complexity: str = Field(..., min_length=2, max_length=50, examples=["O(n)"])
    space_complexity: str = Field(..., min_length=2, max_length=50, examples=["O(n)"])
    notes: str | None = Field(
        default=None,
        examples=["Used unordered_map to store seen value -> index in a single pass."],
    )


class SubmissionCreate(SubmissionBase):
    pass


class SubmissionOut(SubmissionBase):
    id: int
    user_id: int
    solved_at: datetime
    model_config = ConfigDict(from_attributes=True)


# --- Analytics Schemas ---
class DifficultyCount(BaseModel):
    difficulty: str
    problem_count: int
    submission_count: int


class TopicStats(BaseModel):
    topic_id: int
    topic_name: str
    topic_slug: str
    problem_count: int
    submission_count: int


class RevisionProblemItem(BaseModel):
    id: int
    title: str
    slug: str
    difficulty: str
    topic_name: str
    solution_path: str | None


class StatsOverview(BaseModel):
    total_problems: int
    total_submissions: int
    revision_due_count: int
    by_difficulty: list[DifficultyCount]
    by_topic: list[TopicStats]
    problems_due_for_revision: list[RevisionProblemItem]