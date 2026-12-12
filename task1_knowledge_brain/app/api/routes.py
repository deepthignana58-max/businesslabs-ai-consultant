
import logging
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from task1_knowledge_brain.app.ingestion.database import get_connection
from task1_knowledge_brain.app.retrieval.answer import generate_answer

logger = logging.getLogger(__name__)

router = APIRouter()


class QueryRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class FeedbackRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    expert_correction: str = Field(min_length=3, max_length=10000)
    original_answer: Optional[str] = None
    source_url: Optional[str] = None


class EscalationRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    reason: str = Field(min_length=3, max_length=2000)


@router.post("/query")
def query_knowledge(request: QueryRequest):
    try:
        result = generate_answer(request.question)

        if result["needs_human"]:
            with get_connection() as connection:
                connection.execute(
                    """
                    INSERT INTO escalations
                    (question, reason, created_at)
                    VALUES (?, ?, ?)
                    """,
                    (
                        request.question,
                        "No reliable answer found in support documentation.",
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )

        return result

    except Exception:
        logger.exception("Knowledge query failed")
        raise HTTPException(
            status_code=500,
            detail="Knowledge query failed.",
        )


@router.post("/escalations")
def create_escalation(request: EscalationRequest):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO escalations (question, reason, created_at)
            VALUES (?, ?, ?)
            """,
            (
                request.question,
                request.reason,
                datetime.now(timezone.utc).isoformat(),
            ),
        )

        escalation_id = cursor.lastrowid

    return {
        "message": "Escalation created successfully.",
        "escalation_id": escalation_id,
        "status": "pending",
    }


@router.get("/escalations/pending")
def get_pending_escalations():
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT * FROM escalations
            WHERE status = 'pending'
            ORDER BY created_at DESC
            """
        ).fetchall()

    return {
        "count": len(rows),
        "escalations": [dict(row) for row in rows],
    }


@router.post("/escalations/{escalation_id}/resolve")
def resolve_escalation(escalation_id: int, expert_response: str):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE escalations
            SET status = 'resolved',
                expert_response = ?,
                resolved_at = ?
            WHERE id = ? AND status = 'pending'
            """,
            (
                expert_response,
                datetime.now(timezone.utc).isoformat(),
                escalation_id,
            ),
        )

        updated_rows = cursor.rowcount
        connection.commit()

    if updated_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Pending escalation not found.",
        )

    return {
        "message": "Escalation resolved successfully.",
        "escalation_id": escalation_id,
        "status": "resolved",
    }


@router.post("/feedback")
def submit_feedback(request: FeedbackRequest):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO feedback
            (question, original_answer, expert_correction,
             source_url, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                request.question,
                request.original_answer,
                request.expert_correction,
                request.source_url,
                datetime.now(timezone.utc).isoformat(),
            ),
        )

        feedback_id = cursor.lastrowid

    return {
        "message": "Expert feedback saved successfully.",
        "feedback_id": feedback_id,
        "applied_to_knowledge": False,
    }


@router.post("/feedback/{feedback_id}/approve")
def approve_feedback(feedback_id: int):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE feedback
            SET applied_to_knowledge = 1
            WHERE id = ?
            """,
            (feedback_id,),
        )

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Feedback record not found.",
            )

    return {
        "message": "Expert feedback approved successfully.",
        "feedback_id": feedback_id,
        "applied_to_knowledge": True,
    }
