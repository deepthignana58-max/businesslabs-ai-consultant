
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

from task1_knowledge_brain.app.scraper.sitemap import fetch_sitemap


DATA_DIR = Path("task1_knowledge_brain/data")
SNAPSHOT_FILE = DATA_DIR / "sitemap_snapshot.json"


def load_previous_snapshot() -> dict:
    if not SNAPSHOT_FILE.exists():
        return {}

    with SNAPSHOT_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_snapshot(articles: dict[str, str]) -> None:
    snapshot = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "articles": articles,
    }

    with SNAPSHOT_FILE.open("w", encoding="utf-8") as file:
        json.dump(snapshot, file, indent=2)


async def check_sitemap_changes() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    entries = await fetch_sitemap()

    current_articles = {
        entry["url"]: entry["lastmod"]
        for entry in entries
    }

    previous_snapshot = load_previous_snapshot()
    previous_articles = previous_snapshot.get("articles", {})

    if not previous_articles:
        print("First sitemap snapshot. No historical comparison available.")
    else:
        current_urls = set(current_articles)
        previous_urls = set(previous_articles)

        added = current_urls - previous_urls
        removed = previous_urls - current_urls

        updated = {
            url for url in current_urls & previous_urls
            if current_articles[url] != previous_articles[url]
        }

        print(f"New articles: {len(added)}")
        for url in sorted(added):
            print("ADDED:", url)

        print(f"Removed articles: {len(removed)}")
        for url in sorted(removed):
            print("REMOVED:", url)

        print(f"Updated articles: {len(updated)}")
        for url in sorted(updated):
            print("UPDATED:", url)

    save_snapshot(current_articles)
    print(f"Snapshot saved. Total articles: {len(current_articles)}")


if __name__ == "__main__":
    asyncio.run(check_sitemap_changes())
