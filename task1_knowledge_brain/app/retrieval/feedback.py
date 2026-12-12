from datetime import datetime, timezone

from task1_knowledge_brain.app.ingestion.database import get_connection


def get_relevant_feedback(question: str) -> list[dict]:
    """Retrieve previously approved expert corrections."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT question, expert_correction, source_url
            FROM feedback
            WHERE applied_to_knowledge = 1
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def save_expert_feedback(
    question: str,
    expert_correction: str,
    original_answer: str | None = None,
    source_url: str | None = None,
) -> int:
    """Save an expert correction for future knowledge updates."""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO feedback (
                question, original_answer, expert_correction,
                source_url, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                question,
                original_answer,
                expert_correction,
                source_url,
                datetime.now(timezone.utc).isoformat(),
            ),
        )

        return cursor.lastrowid