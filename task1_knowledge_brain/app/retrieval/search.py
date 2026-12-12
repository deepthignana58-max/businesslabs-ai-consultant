
import sqlite3
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


DATABASE_PATH = Path("task1_knowledge_brain/data/knowledge.db")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def search_knowledge(
    question: str,
    top_k: int = 5
) -> list[dict]:
    """Find the most relevant knowledge chunks using cosine similarity."""

    query_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        rows = connection.execute("""
            SELECT
                chunks.text,
                chunks.embedding,
                articles.title,
                articles.url
            FROM chunks
            JOIN articles
                ON chunks.article_id = articles.id
            WHERE chunks.embedding IS NOT NULL
        """).fetchall()
    finally:
        connection.close()

    results = []

    for row in rows:
        stored_embedding = np.frombuffer(
            row["embedding"],
            dtype=np.float32
        )

        score = float(np.dot(query_embedding, stored_embedding))

        results.append({
            "title": row["title"],
            "url": row["url"],
            "text": row["text"],
            "score": score,
        })

    # Keep only the highest-scoring chunk from each article.
    unique_results = {}

    for item in sorted(
        results,
        key=lambda item: item["score"],
        reverse=True
    ):
        if item["url"] not in unique_results:
            unique_results[item["url"]] = item

    return list(unique_results.values())[:top_k]
