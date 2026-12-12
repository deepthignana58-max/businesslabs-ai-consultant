
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DATABASE_PATH = Path("task2_inbox_agent/data/inbox.db")
AUTONOMY_THRESHOLD = 20


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_review_db():
    """Create review, autonomy, and mock email outbox tables."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_email TEXT NOT NULL,
                subject TEXT NOT NULL,
                original_draft TEXT NOT NULL,
                final_draft TEXT,
                approved INTEGER NOT NULL DEFAULT 0,
                reviewer_feedback TEXT,
                created_at TEXT NOT NULL,
                reviewed_at TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS autonomy_state (
                email_kind TEXT PRIMARY KEY,
                consecutive_unchanged_approvals INTEGER NOT NULL DEFAULT 0,
                auto_send_eligible INTEGER NOT NULL DEFAULT 0,
                last_quality_status TEXT,
                updated_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sent_emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                review_id INTEGER NOT NULL UNIQUE,
                recipient TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                send_mode TEXT NOT NULL,
                sent_at TEXT NOT NULL,
                FOREIGN KEY (review_id) REFERENCES reviews(id)
            )
        """)


def classify_email(subject):
    """Create a consistent category key from an email subject."""

    words = re.findall(r"[a-z0-9]+", subject.lower())
    return " ".join(words[:5]) or "uncategorized"


def save_draft(email, draft):
    """Save a generated draft for human review."""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO reviews (
                customer_email,
                subject,
                original_draft,
                created_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                email["sender"],
                email["subject"],
                draft,
                datetime.now(timezone.utc).isoformat(),
            ),
        )

        return cursor.lastrowid


def submit_review(
    review_id,
    approved,
    edited_draft=None,
    reviewer_feedback=None,
):
    """Save human review and update the autonomy streak."""

    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        review = connection.execute(
            """
            SELECT subject, original_draft, reviewed_at
            FROM reviews
            WHERE id = ?
            """,
            (review_id,),
        ).fetchone()

        if not review:
            return False

        if review["reviewed_at"] is not None:
            raise ValueError("This review has already been submitted.")

        final_draft = (
            edited_draft
            if edited_draft is not None
            else review["original_draft"]
        )

        if not final_draft.strip():
            raise ValueError("The final draft cannot be empty.")

        unchanged = (
            bool(approved)
            and final_draft.strip() == review["original_draft"].strip()
        )

        connection.execute(
            """
            UPDATE reviews
            SET approved = ?,
                final_draft = ?,
                reviewer_feedback = ?,
                reviewed_at = ?
            WHERE id = ?
            """,
            (
                int(approved),
                final_draft,
                reviewer_feedback,
                now,
                review_id,
            ),
        )

        email_kind = classify_email(review["subject"])

        existing = connection.execute(
            """
            SELECT consecutive_unchanged_approvals
            FROM autonomy_state
            WHERE email_kind = ?
            """,
            (email_kind,),
        ).fetchone()

        previous_streak = (
            existing["consecutive_unchanged_approvals"]
            if existing
            else 0
        )

        new_streak = previous_streak + 1 if unchanged else 0
        eligible = int(new_streak >= AUTONOMY_THRESHOLD)

        quality_status = (
            "unchanged_approved"
            if unchanged
            else "edited_or_rejected"
        )

        connection.execute(
            """
            INSERT INTO autonomy_state (
                email_kind,
                consecutive_unchanged_approvals,
                auto_send_eligible,
                last_quality_status,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(email_kind) DO UPDATE SET
                consecutive_unchanged_approvals =
                    excluded.consecutive_unchanged_approvals,
                auto_send_eligible = excluded.auto_send_eligible,
                last_quality_status = excluded.last_quality_status,
                updated_at = excluded.updated_at
            """,
            (
                email_kind,
                new_streak,
                eligible,
                quality_status,
                now,
            ),
        )

    return True


def get_review(review_id):
    """Retrieve a saved draft and its review."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM reviews
            WHERE id = ?
            """,
            (review_id,),
        ).fetchone()

    return dict(row) if row else None


def get_approved_examples(subject, limit=5):
    """Retrieve previously approved replies for similar subjects."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT subject, original_draft, final_draft,
                   reviewer_feedback
            FROM reviews
            WHERE approved = 1
              AND final_draft IS NOT NULL
            ORDER BY reviewed_at DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    subject_words = set(subject.lower().split())
    examples = []

    for row in rows:
        previous_words = set(row["subject"].lower().split())

        if len(subject_words & previous_words) >= 1:
            examples.append(dict(row))

    return examples


def get_autonomy_status(subject):
    """Check whether an email category has earned auto-send eligibility."""

    email_kind = classify_email(subject)

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT *
            FROM autonomy_state
            WHERE email_kind = ?
            """,
            (email_kind,),
        ).fetchone()

    if not row:
        return {
            "email_kind": email_kind,
            "consecutive_unchanged_approvals": 0,
            "required_approvals": AUTONOMY_THRESHOLD,
            "auto_send_eligible": False,
            "last_quality_status": None,
        }

    return {
        **dict(row),
        "required_approvals": AUTONOMY_THRESHOLD,
        "auto_send_eligible": bool(row["auto_send_eligible"]),
    }


def send_approved_email(review_id, send_mode="manual"):
    """
    Record an approved email in the mock outbox.

    This function does not send a real email.
    Only approved and reviewed drafts can be recorded.
    """

    if send_mode not in {"manual", "automatic"}:
        raise ValueError("Invalid send mode.")

    with get_connection() as connection:
        review = connection.execute(
            """
            SELECT customer_email, subject, final_draft,
                   approved, reviewed_at
            FROM reviews
            WHERE id = ?
            """,
            (review_id,),
        ).fetchone()

        if not review:
            raise ValueError("Review not found.")

        if review["reviewed_at"] is None:
            raise ValueError("Email has not been reviewed.")

        if not review["approved"]:
            raise ValueError("Rejected emails cannot be sent.")

        if not review["final_draft"]:
            raise ValueError("No approved draft is available.")

        if send_mode == "automatic":
            status = get_autonomy_status(review["subject"])

            if not status["auto_send_eligible"]:
                raise ValueError(
                    "Automatic sending requires 20 consecutive "
                    "unchanged approvals for this email category."
                )

        existing = connection.execute(
            """
            SELECT id
            FROM sent_emails
            WHERE review_id = ?
            """,
            (review_id,),
        ).fetchone()

        if existing:
            raise ValueError("This email has already been sent.")

        cursor = connection.execute(
            """
            INSERT INTO sent_emails (
                review_id,
                recipient,
                subject,
                body,
                send_mode,
                sent_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                review_id,
                review["customer_email"],
                review["subject"],
                review["final_draft"],
                send_mode,
                datetime.now(timezone.utc).isoformat(),
            ),
        )

        return {
            "sent_email_id": cursor.lastrowid,
            "review_id": review_id,
            "recipient": review["customer_email"],
            "subject": review["subject"],
            "send_mode": send_mode,
            "status": "recorded_in_mock_outbox",
        }


def get_sent_emails():
    """Retrieve emails recorded in the mock outbox."""

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT *
            FROM sent_emails
            ORDER BY sent_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]
