
import sqlite3
from pathlib import Path


DATABASE_PATH = Path("task1_knowledge_brain/data/knowledge.db")


def get_connection() -> sqlite3.Connection:
    """Create a connection to the knowledge database."""
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection



def initialize_database() -> None:
    """Create the articles, chunks, escalations and feedback tables."""
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS articles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                lastmod TEXT,
                scraped_at TEXT NOT NULL
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                article_id INTEGER NOT NULL,
                chunk_index INTEGER NOT NULL,
                text TEXT NOT NULL,
                embedding BLOB,
                FOREIGN KEY (article_id)
                    REFERENCES articles(id),
                UNIQUE(article_id, chunk_index)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS escalations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                expert_response TEXT,
                created_at TEXT NOT NULL,
                resolved_at TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                original_answer TEXT,
                expert_correction TEXT NOT NULL,
                source_url TEXT,
                created_at TEXT NOT NULL,
                applied_to_knowledge INTEGER NOT NULL DEFAULT 0
            )
        """)

        connection.commit()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized: {DATABASE_PATH}")
