
import httpx

KNOWLEDGE_API = "http://127.0.0.1:8000/query"


async def check_existing_features(query: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(
                KNOWLEDGE_API,
                json={"question": query}
            )
            response.raise_for_status()
            return response.json()

    except (httpx.HTTPError, ValueError):
        return {
            "answer": "Knowledge Brain is currently unavailable.",
            "sources": [],
            "needs_human": True
        }
