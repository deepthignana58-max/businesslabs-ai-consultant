
import json
from datetime import datetime, timezone
from pathlib import Path

from task1_knowledge_brain.app.ingestion.database import (
    get_connection,
    initialize_database,
)


ARTICLES_FILE = Path("task1_knowledge_brain/data/articles.jsonl")


def import_articles() -> None:
    initialize_database()

    imported = 0
    skipped = 0

    with get_connection() as connection:
        with ARTICLES_FILE.open("r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue

                article = json.loads(line)

                cursor = connection.execute(
                    """
                    INSERT INTO articles
                    (url, title, content, lastmod, scraped_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(url) DO UPDATE SET
                        title = excluded.title,
                        content = excluded.content,
                        scraped_at = excluded.scraped_at
                    """,
                    (
                        article["url"],
                        article["title"],
                        article["content"],
                        None,
                        datetime.now(timezone.utc).isoformat(),
                    ),
                )

                if cursor.rowcount == 1:
                    imported += 1
                else:
                    skipped += 1

        connection.commit()

    print(f"New articles imported: {imported}")
    print(f"Existing articles skipped: {skipped}")


if __name__ == "__main__":
    import_articles()
