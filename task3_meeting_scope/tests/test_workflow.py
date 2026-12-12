
import pytest

from task3_meeting_scope.app.analyzer import analyze_transcript
from task3_meeting_scope.app.scope import compare_followup


def test_student_portal_requirements():
    transcript = """
    Goal: Build a student portal.
    Requirements:
    - Student registration and authentication.
    - Course dashboard.
    - Progress tracking.
    - Certificate generation.
    Constraint: Launch within 8 weeks.
    Budget: Not finalized.
    """

    result = analyze_transcript(transcript)

    assert len(result.requirements) == 4
    assert len(result.goals) >= 1


def test_healthcare_requirements():
    transcript = """
    Goal: Create a healthcare web application.
    Requirements:
    - Patient registration and login.
    - Appointment booking and cancellation.
    - Admin dashboard.
    - Email notifications.
    Constraint: Deliver within 6 weeks.
    Budget: Limited.
    """

    result = analyze_transcript(transcript)

    assert len(result.requirements) == 4


def test_ecommerce_followup_scope_creep():
    original_scope = [
        "Product catalogue and search",
        "Customer registration and login",
        "Shopping cart and checkout",
        "Admin product management"
    ]

    followup = """
    We also want a mobile application,
    loyalty points, live delivery tracking
    and integration with an external accounting platform.
    """

    result = compare_followup(original_scope, followup)

    assert len(result["potential_out_of_scope_changes"]) == 4
    assert result["requires_human_review"] is True


def test_followup_does_not_change_original_scope():
    original_scope = ["Product catalogue and search"]

    result = compare_followup(
        original_scope,
        "We want a mobile application and loyalty points."
    )

    assert original_scope == ["Product catalogue and search"]
    assert len(result["potential_out_of_scope_changes"]) == 2


def test_empty_transcript_is_rejected():
    with pytest.raises(Exception):
        analyze_transcript("")
