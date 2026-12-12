
import json
import sqlite3
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


DATABASE_PATH = Path("task1_knowledge_brain/data/knowledge.db")
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 180
CHUNK_OVERLAP = 30


def split_into_chunks(text: str) -> list[str]:
    words = text.split()
    chunks = []

    start = 0
    while start < len(words):
        end = start + CHUNK_SIZE
        chunk = " ".join(words[start:end])

        if chunk.strip():
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def main() -> None:
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    connection = sqlite3.connect(DATABASE_PATH)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            article_id INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding BLOB,
            FOREIGN KEY (article_id) REFERENCES articles(id),
            UNIQUE(article_id, chunk_index)
        )
    """)

    articles = connection.execute(
        "SELECT id, title, content FROM articles"
    ).fetchall()

    total_chunks = 0

    for article_id, title, content in articles:
        full_text = f"{title}\n\n{content}"
        chunks = split_into_chunks(full_text)

        connection.execute(
            "DELETE FROM chunks WHERE article_id = ?",
            (article_id,)
        )

        if not chunks:
            continue

        embeddings = model.encode(
            chunks,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            connection.execute(
                """
                INSERT INTO chunks
                (article_id, chunk_index, text, embedding)
                VALUES (?, ?, ?, ?)
                """,
                (
                    article_id,
                    index,
                    chunk,
                    np.asarray(embedding, dtype=np.float32).tobytes()
                )
            )

        total_chunks += len(chunks)

    connection.commit()
    connection.close()

    print(f"Articles processed: {len(articles)}")
    print(f"Text chunks created: {total_chunks}")


if __name__ == "__main__":
    main()
