
import re
from .models import MeetingAnalysis, Requirement


FEATURE_KEYWORDS = [
    "register", "registration", "login", "authentication",
    "course", "dashboard", "progress", "certificate",
    "appointment", "booking", "cancellation", "notification",
    "email", "payment", "product", "catalogue", "catalog",
    "search", "cart", "checkout", "admin", "report",
    "mobile application", "mobile app", "loyalty",
    "delivery tracking", "accounting integration",
    "tracking", "upload", "download"
]


def clean_line(line: str) -> str:
    return re.sub(r"^\s*[-*•\d.]+\s*", "", line).strip()


def analyze_transcript(transcript: str) -> MeetingAnalysis:
    if not transcript or not transcript.strip():
        raise ValueError("Meeting transcript cannot be empty.")
    lines = [clean_line(line) for line in transcript.splitlines() if line.strip()]

    goals = []
    requirements = []
    constraints = []
    unknowns = []

    section = ""

    for line in lines:
        lower = line.lower()

        if lower.startswith("follow-up:") or lower.startswith("follow up:"):
            continue

        if lower.startswith("goal:"):
            goals.append(line.split(":", 1)[1].strip())
            continue

        if lower.startswith("requirements:"):
            section = "requirements"
            continue

        if lower.startswith("constraint:") or lower.startswith("budget:"):
            constraints.append(line)
            section = ""
            continue

        if lower.startswith("client:"):
            continue

        if section == "requirements":
            requirements.append(
                Requirement(
                    description=line,
                    category="functional",
                    priority="high"
                )
            )
            continue

        if any(keyword in lower for keyword in FEATURE_KEYWORDS):
            requirements.append(
                Requirement(
                    description=line,
                    category="functional",
                    priority="medium"
                )
            )

    if not goals:
        goals.append("Project goals need confirmation.")

    if not requirements:
        unknowns.append("Specific functional requirements were not clearly stated.")

    if not any("budget" in item.lower() for item in constraints):
        unknowns.append("Budget needs confirmation.")

    if not any("deadline" in item.lower() or "within" in item.lower()
               or "launch" in item.lower() or "delivered" in item.lower()
               for item in constraints):
        unknowns.append("Delivery timeline needs confirmation.")

    questions = []

    if not requirements:
        questions.append("What are the main features the system must provide?")

    if not any("budget" in item.lower() for item in constraints):
        questions.append("What is the expected project budget?")

    if not any("deadline" in item.lower() or "within" in item.lower()
               or "launch" in item.lower() or "delivered" in item.lower()
               for item in constraints):
        questions.append("What is the expected delivery deadline?")

    if not any(term in transcript.lower() for term in ["web", "website", "mobile"]):
        questions.append("Should this be a web application, mobile application, or both?")

    return MeetingAnalysis(
        goals=list(dict.fromkeys(goals)),
        requirements=requirements,
        constraints=constraints,
        unknowns=unknowns,
        clarification_questions=questions
    )
