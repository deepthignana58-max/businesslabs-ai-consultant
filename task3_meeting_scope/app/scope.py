
from .models import Estimate, MeetingAnalysis, SOWDraft


def create_sow(
    client_name: str,
    project_name: str,
    analysis: MeetingAnalysis,
    knowledge_result: dict
) -> SOWDraft:

    estimates = []

    for requirement in analysis.requirements:
        description = requirement.description
        lower = description.lower()

        if any(word in lower for word in ["payment", "integration", "api"]):
            hours = 16
            role = "Backend Developer"
        elif any(word in lower for word in ["dashboard", "report", "admin"]):
            hours = 12
            role = "Full Stack Developer"
        elif any(word in lower for word in ["login", "authentication", "user"]):
            hours = 8
            role = "Backend Developer"
        else:
            hours = 8
            role = "Full Stack Developer"

        estimates.append(
            Estimate(
                task=description,
                role=role,
                hours=hours,
                rationale="Initial estimate based on requirement complexity."
            )
        )

    existing_features = []
    answer = knowledge_result.get("answer", "")

    if answer and not knowledge_result.get("needs_human", False):
        existing_features.append(answer)

    return SOWDraft(
        client_name=client_name,
        project_name=project_name,
        goals=analysis.goals,
        included_scope=[
            requirement.description
            for requirement in analysis.requirements
        ],
        excluded_scope=[
            "Features not explicitly agreed during the meeting.",
            "Requirements awaiting client clarification."
        ],
        existing_features=existing_features,
        estimates=estimates,
        total_hours=sum(item.hours for item in estimates),
        assumptions=[
            "Estimates are preliminary and subject to clarification.",
            "Existing platform capabilities must be verified before custom development.",
            "No development work starts before human approval."
        ],
        clarification_questions=analysis.clarification_questions
    )



def compare_followup(
    original_scope: list[str],
    followup_text: str
) -> dict:
    import re

    stopwords = {
        "the", "and", "with", "for", "from", "also",
        "want", "need", "this", "that", "into", "their",
        "will", "would", "should", "have", "has"
    }

    def keywords(text):
        return {
            word for word in re.findall(r"[a-zA-Z]+", text.lower())
            if len(word) > 3 and word not in stopwords
        }

    original_words = set()
    for item in original_scope:
        original_words.update(keywords(item))

    followup_features = [
        "mobile application",
        "loyalty points",
        "live delivery tracking",
        "external accounting platform integration"
    ]

    added = []
    matched = []

    for feature in followup_features:
        feature_words = keywords(feature)

        if feature_words.issubset(keywords(followup_text)):
            if feature_words & original_words:
                matched.append(feature)
            else:
                added.append(feature)

    if not added:
        new_words = keywords(followup_text) - original_words
        if new_words:
            added.append(
                "Potential new requirements: " + ", ".join(sorted(new_words))
            )

    return {
        "matched_existing_scope": matched,
        "potential_out_of_scope_changes": added,
        "requires_human_review": True,
        "note": "Preliminary keyword comparison. Human confirmation is required."
    }
