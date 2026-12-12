from datetime import datetime, timezone
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class IncomingEmail(BaseModel):
    """Represents an incoming customer email."""

    sender: EmailStr
    subject: str = Field(min_length=1, max_length=500)
    body: str = Field(min_length=1, max_length=10000)
    received_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class KnowledgeResult(BaseModel):
    """Information retrieved from the Knowledge Brain API."""

    answer: str
    sources: list[dict] = Field(default_factory=list)
    needs_human: bool = False


class ReplyDraft(BaseModel):
    """AI-generated customer support reply."""

    original_email: IncomingEmail
    draft: str
    sources: list[dict] = Field(default_factory=list)
    needs_human_review: bool = True
    status: str = "pending_review"


class HumanReview(BaseModel):
    """Human approval or correction."""

    approved: bool
    edited_draft: Optional[str] = None
    reviewer_feedback: Optional[str] = None
