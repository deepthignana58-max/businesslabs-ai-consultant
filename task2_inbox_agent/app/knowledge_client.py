import httpx

KNOWLEDGE_API_URL = "http://127.0.0.1:8000/query"


async def search_knowledge(question: str) -> dict:
    """Retrieve relevant support information from Task 1."""

    payload = {"question": question}

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                KNOWLEDGE_API_URL,
                json=payload,
            )
            response.raise_for_status()
            return response.json()

    except httpx.HTTPError as error:
        return {
            "answer": "Knowledge Brain is currently unavailable.",
            "sources": [],
            "needs_human": True,
            "error": str(error),
        }