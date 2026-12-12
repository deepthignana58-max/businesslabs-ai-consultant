from fastapi.testclient import TestClient
import uuid
from task2_inbox_agent.app.main import app

client = TestClient(app)


def test_home_endpoint():
    response = client.get("/")

    assert response.status_code == 200
def test_process_email_creates_reply_draft():
    payload = {
        "sender": "customer@example.com",
        "subject": "How do I create an email mailbox?",
        "body": "Please explain how to create a mailbox in my account."
    }

    response = client.post("/process-email", json=payload)

    assert response.status_code == 200

    data = response.json()

    assert "draft" in data
    assert data["needs_human_review"] is True
    assert data["status"] == "pending_review"
    assert data["review_id"] is not None
def test_human_approval_updates_review():
    payload = {
        "sender": "customer@example.com",
        "subject": "How do I create an email mailbox?",
        "body": "Please explain how to create a mailbox in my account."
    }

    response = client.post("/process-email", json=payload)
    assert response.status_code == 200

    data = response.json()
    review_id = data["review_id"]

    approval = client.post(
        f"/reviews/{review_id}/submit",
        json={
            "approved": True,
            "edited_draft": data["draft"]
        }
    )

    assert approval.status_code == 200
    assert approval.json()["approved"] is True
    assert approval.json()["review_id"] == review_id
def test_autonomy_requires_20_unchanged_approvals():
    subject = f"Autonomy threshold verification {uuid.uuid4().hex}"
    for i in range(20):
        payload = {
            "sender": "customer@example.com",
            "subject": subject,
            "body": "How can I create an email mailbox?"
        }

        response = client.post("/process-email", json=payload)
        assert response.status_code == 200

        data = response.json()

        approval = client.post(
            f"/reviews/{data['review_id']}/submit",
            json={
                "approved": True,
                "edited_draft": data["draft"]
            }
        )

        assert approval.status_code == 200

        if i == 18:
            status = client.get(f"/autonomy/{subject}")
            assert status.json()["auto_send_eligible"] is False

    status = client.get(f"/autonomy/{subject}")

    assert status.status_code == 200
    assert status.json()["consecutive_unchanged_approvals"] == 20
    assert status.json()["auto_send_eligible"] is True
def test_edited_draft_resets_autonomy_streak():
     

    subject = f"Autonomy threshold verification {uuid.uuid4().hex}"
    # Build a streak of 3 unchanged approvals
    for _ in range(3):
        response = client.post(
            "/process-email",
            json={
                "sender": "customer@example.com",
                "subject": subject,
                "body": "How can I create an email mailbox?"
            }
        )

        data = response.json()

        client.post(
            f"/reviews/{data['review_id']}/submit",
            json={
                "approved": True,
                "edited_draft": data["draft"]
            }
        )

    # Submit an edited draft
    response = client.post(
        "/process-email",
        json={
            "sender": "customer@example.com",
            "subject": subject,
            "body": "How can I create an email mailbox?"
        }
    )

    data = response.json()

    edited_draft = data["draft"] + "\nAdditional clarification added."

    approval = client.post(
        f"/reviews/{data['review_id']}/submit",
        json={
            "approved": True,
            "edited_draft": edited_draft
        }
    )

    assert approval.status_code == 200

    status = client.get(f"/autonomy/{subject}")

    assert status.json()["consecutive_unchanged_approvals"] == 0
    assert status.json()["auto_send_eligible"] is False