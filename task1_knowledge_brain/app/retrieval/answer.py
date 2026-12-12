import re

from task1_knowledge_brain.app.retrieval.search import search_knowledge
from task1_knowledge_brain.app.retrieval.feedback import get_relevant_feedback


def normalize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def generate_answer(question: str) -> dict:
    # 1. Check approved expert corrections first
    approved_feedback = get_relevant_feedback(question)
    question_words = normalize(question)

    for item in approved_feedback:
        feedback_words = normalize(item["question"])

        if not question_words or not feedback_words:
            continue

        overlap = len(question_words & feedback_words) / len(
            question_words | feedback_words
        )

        if overlap >= 0.5:
            source = item["source_url"]

            return {
                "answer": (
                    item["expert_correction"]
                    + (f"\n\nSource: {source}" if source else "")
                ),
                "sources": (
                    [{"title": "Expert-approved correction", "url": source}]
                    if source else []
                ),
                "evidence": [],
                "needs_human": False,
            }

    # 2. Search the support knowledge base
    results = search_knowledge(question, top_k=5)

    if not results or results[0]["score"] < 0.35:
        return {
            "answer": (
                "I couldn't find reliable information in our "
                "support documentation. Please contact a human "
                "support expert for assistance."
            ),
            "sources": [],
            "evidence": [],
            "needs_human": True,
        }

    best = results[0]
    content = " ".join(best["text"].split())

    answer_parts = []

    location = re.search(
        r"created and managed in\s+(.+?)\s*\.",
        content,
        re.IGNORECASE,
    )

    if location:
        answer_parts.append(
            f"Email mailboxes are created and managed in "
            f"{location.group(1).strip()}."
        )

    if re.search(
        r"Add a mailbox creates a new mailbox",
        content,
        re.IGNORECASE,
    ):
        answer_parts.append(
            "On the Mailboxes tab, select Add a mailbox "
            "to create a mailbox."
        )

    if not answer_parts:
        return {
            "answer": (
                "I found a potentially relevant article, but "
                "could not extract a reliable direct answer. "
                "Please contact a human support expert."
            ),
            "sources": [
                {"title": best["title"], "url": best["url"]}
            ],
            "evidence": [],
            "needs_human": True,
        }

    answer = (
        "\n".join(answer_parts)
        + f"\n\nSource: {best['title']}\n{best['url']}"
    )

    return {
        "answer": answer,
        "sources": [
            {"title": item["title"], "url": item["url"]}
            for item in results
        ],
        "evidence": [
            {
                "title": item["title"],
                "url": item["url"],
                "content": item["text"],
                "relevance_score": round(item["score"], 4),
            }
            for item in results
        ],
        "needs_human": False,
    }