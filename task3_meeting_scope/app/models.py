
from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field


class MeetingRequest(BaseModel):
    client_name: str = Field(min_length=1)
    transcript: str = Field(min_length=20)
    project_name: Optional[str] = None


class Requirement(BaseModel):
    description: str
    category: str = "functional"
    priority: str = "medium"


class MeetingAnalysis(BaseModel):
    goals: list[str]
    requirements: list[Requirement]
    constraints: list[str]
    unknowns: list[str]
    clarification_questions: list[str]


class Estimate(BaseModel):
    task: str
    role: str
    hours: int
    rationale: str


class SOWDraft(BaseModel):
    client_name: str
    project_name: str
    goals: list[str]
    included_scope: list[str]
    excluded_scope: list[str]
    existing_features: list[str]
    estimates: list[Estimate]
    total_hours: int
    assumptions: list[str]
    clarification_questions: list[str]
    status: str = "pending_approval"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class FollowUpRequest(BaseModel):
    transcript: str = Field(min_length=10)


class ApprovalRequest(BaseModel):
    approved: bool
    comments: Optional[str] = None
