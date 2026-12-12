
from task2_inbox_agent.app.knowledge_client import search_knowledge
from task2_inbox_agent.app.review import get_approved_examples



def apply_human_style(draft: str, examples: list[dict]) -> str:
    """Reuse greeting and sign-off from approved human replies."""

    if not examples:
        return draft

    example = examples[0].get("final_draft", "").strip()

    if not example:
        return draft

    lines = example.splitlines()
    greeting = lines[0] if lines else "Hello,"

    sign_off_index = next(
        (
            i for i, line in enumerate(lines)
            if line.strip().lower().startswith("best regards")
        ),
        None,
    )

    if sign_off_index is None:
        return draft

    sign_off = "\n".join(lines[sign_off_index:]).strip()

    draft_lines = draft.splitlines()
    body_lines = draft_lines[2:]

    # Remove trailing blank lines.
    while body_lines and not body_lines[-1].strip():
        body_lines.pop()

    # Remove the generated sign-off and sender name.
    if body_lines and body_lines[-1].strip().lower() == "support team":
        body_lines.pop()

    while body_lines and not body_lines[-1].strip():
        body_lines.pop()

    if body_lines and body_lines[-1].strip().lower().startswith("best regards"):
        body_lines.pop()

    body = "\n".join(body_lines).strip()

    return f"{greeting}\n\n{body}\n\n{sign_off}"



def generate_reply(email: dict, knowledge: dict, examples=None) -> dict:
    """Generate a support reply using knowledge and approved human style."""

    if knowledge.get("needs_human"):
        return {
            "draft": (
                "Hello,\n\n"
                "Thank you for contacting our support team. "
                "We are reviewing your request and will get back "
                "to you with accurate information shortly.\n\n"
                "Best regards,\nSupport Team"
            ),
            "sources": knowledge.get("sources", []),
            "needs_human_review": True,
        }

    answer = knowledge.get("answer", "").strip()

    if not answer:
        return {
            "draft": (
                "Hello,\n\n"
                "Thank you for contacting support. "
                "Our team will review your request and assist you shortly.\n\n"
                "Best regards,\nSupport Team"
            ),
            "sources": [],
            "needs_human_review": True,
        }

    draft = (
        "Hello,\n\n"
        "Thank you for contacting our support team.\n\n"
        f"{answer}\n\n"
        "Please let us know if you need any further assistance.\n\n"
        "Best regards,\nSupport Team"
    )

    draft = apply_human_style(draft, examples or [])

    return {
        "draft": draft,
        "sources": knowledge.get("sources", []),
        "needs_human_review": True,
    }


async def process_email(email: dict) -> dict:
    """Retrieve knowledge and prepare a human-reviewed email draft."""

    question = email["body"].strip()

    knowledge = await search_knowledge(question)

    examples = get_approved_examples(email["subject"])

    reply = generate_reply(email, knowledge, examples)

    return {
        "customer": email["sender"],
        "subject": f"Re: {email['subject']}",
        **reply,
        "status": "pending_review",
        "learning_examples_used": len(examples),
    }
