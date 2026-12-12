
import math
import os
import re
import sqlite3
from collections import Counter
from pathlib import Path

DATABASE_PATH = Path("task1_knowledge_brain/data/knowledge.db")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Keep semantic search locally. Render can use lightweight keyword search.
SEARCH_MODE = os.getenv("SEARCH_MODE", "semantic").lower()

_model = None


def get_model():
    global _model

    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)

    return _model


def keyword_similarity(question: str, text: str) -> float:
    stop_words = {
        "a", "an", "the", "is", "are", "was", "were", "do",
        "does", "did", "how", "what", "where", "when", "why",
        "i", "you", "we", "they", "it", "to", "in", "on",
        "for", "of", "and", "or", "can", "could", "would",
        "should", "my", "me", "with", "please"
    }

    def tokenize(value):
        words = re.findall(r"[a-z0-9]+", value.lower())
        return [word for word in words if word not in stop_words]

    query_words = tokenize(question)
    text_words = tokenize(text)

    if not query_words or not text_words:
        return 0.0

    query_counts = Counter(query_words)
    text_counts = Counter(text_words)

    common_words = set(query_counts) & set(text_counts)

    dot_product = sum(
        query_counts[word] * text_counts[word]
        for word in common_words
    )

    query_norm = math.sqrt(sum(value ** 2 for value in query_counts.values()))
    text_norm = math.sqrt(sum(value ** 2 for value in text_counts.values()))

    if query_norm == 0 or text_norm == 0:
        return 0.0

    return dot_product / (query_norm * text_norm)


def search_knowledge(
    question: str,
    top_k: int = 5
) -> list[dict]:
    """Find relevant knowledge chunks using the configured search mode."""

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        if SEARCH_MODE == "semantic":
            model = get_model()
            query_embedding = model.encode(
                question,
                normalize_embeddings=True
            )

            import numpy as np

            rows = connection.execute("""
                SELECT
                    chunks.text,
                    chunks.embedding,
                    articles.title,
                    articles.url
                FROM chunks
                JOIN articles ON chunks.article_id = articles.id
                WHERE chunks.embedding IS NOT NULL
            """).fetchall()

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

        else:
            rows = connection.execute("""
                SELECT
                    chunks.text,
                    articles.title,
                    articles.url
                FROM chunks
                JOIN articles ON chunks.article_id = articles.id
            """).fetchall()

            results = []

            for row in rows:
                score = keyword_similarity(
                    question,
                    row["title"] + " " + row["text"]
                )

                results.append({
                    "title": row["title"],
                    "url": row["url"],
                    "text": row["text"],
                    "score": score,
                })

    finally:
        connection.close()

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
