
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from task2_inbox_agent.app.models import IncomingEmail
from task2_inbox_agent.app.drafting import process_email
from task2_inbox_agent.app.review import (
    initialize_review_db,
    save_draft,
    submit_review,
    get_review,
    get_autonomy_status,
    send_approved_email,
    get_sent_emails,
)

app = FastAPI(
    title="BusinessLabs Inbox Agent",
    description="Customer support email drafting and review system",
    version="1.0.0",
)

initialize_review_db()


class ReviewSubmission(BaseModel):
    approved: bool
    edited_draft: str | None = None
    reviewer_feedback: str | None = None


@app.get("/")
async def home():
    return {
        "service": "Inbox Agent",
        "status": "running",
    }


@app.post("/process-email")
async def process_customer_email(email: IncomingEmail):
    try:
        result = await process_email(email.model_dump())

        review_id = save_draft(
            email.model_dump(),
            result["draft"],
        )

        result["review_id"] = review_id
        return result

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process customer email.",
        )


@app.get("/reviews/{review_id}")
async def retrieve_review(review_id: int):
    review = get_review(review_id)

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found.",
        )

    return review


@app.post("/reviews/{review_id}/submit")
async def review_email(
    review_id: int,
    request: ReviewSubmission,
):
    review = get_review(review_id)

    if not review:
        raise HTTPException(
            status_code=404,
            detail="Review not found.",
        )

    final_draft = (
        request.edited_draft
        if request.edited_draft is not None
        else review["original_draft"]
    )

    try:
        updated = submit_review(
            review_id=review_id,
            approved=request.approved,
            edited_draft=final_draft,
            reviewer_feedback=request.reviewer_feedback,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Review could not be updated.",
        )

    return {
        "review_id": review_id,
        "approved": request.approved,
        "message": "Human review saved successfully.",
    }


@app.get("/autonomy/{subject}")
async def check_autonomy(subject: str):
    return get_autonomy_status(subject)


@app.post("/reviews/{review_id}/send")
async def send_reviewed_email(review_id: int):
    """Record a human-approved email in the mock outbox."""

    try:
        return send_approved_email(
            review_id=review_id,
            send_mode="manual",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.post("/reviews/{review_id}/auto-send")
async def auto_send_reviewed_email(review_id: int):
    """Record an eligible email in the mock outbox."""

    try:
        return send_approved_email(
            review_id=review_id,
            send_mode="automatic",
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


@app.get("/sent-emails")
async def list_sent_emails():
    """View emails recorded in the mock outbox."""

    return get_sent_emails()
