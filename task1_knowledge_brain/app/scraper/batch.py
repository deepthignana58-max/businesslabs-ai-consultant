
import asyncio
import json
from pathlib import Path

from task1_knowledge_brain.app.scraper.article import scrape_article
from task1_knowledge_brain.app.scraper.sitemap import fetch_sitemap


DATA_DIR = Path("task1_knowledge_brain/data")
ARTICLES_FILE = DATA_DIR / "articles.jsonl"
CHECKPOINT_FILE = DATA_DIR / "checkpoint.json"

BATCH_SIZE = 1
DELAY_SECONDS = 1


def load_checkpoint() -> set[str]:
    """Load URLs that have already been scraped."""
    if not CHECKPOINT_FILE.exists():
        return set()

    with CHECKPOINT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return set(data.get("completed_urls", []))


def save_checkpoint(completed_urls: set[str]) -> None:
    """Save progress so scraping can resume later."""
    with CHECKPOINT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            {"completed_urls": sorted(completed_urls)},
            file,
            indent=2,
        )


async def scrape_all_articles() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    sitemap_entries = await fetch_sitemap()

    article_urls = [
    entry["url"] for entry in sitemap_entries
    ]
    

    completed_urls = load_checkpoint()
    pending_urls = [
        url for url in article_urls
        if url not in completed_urls
    ]
    pending_urls = pending_urls[:3]

    print(f"Articles discovered: {len(article_urls)}")
    print(f"Already completed: {len(completed_urls)}")
    print(f"Remaining: {len(pending_urls)}")

    for start in range(0, len(pending_urls), BATCH_SIZE):
        batch = pending_urls[start:start + BATCH_SIZE]

        for url in batch:
            try:
                article = await scrape_article(url)

                with ARTICLES_FILE.open(
                    "a", encoding="utf-8"
                ) as file:
                    file.write(
                        json.dumps(article, ensure_ascii=False) + "\n"
                    )

                completed_urls.add(url)
                save_checkpoint(completed_urls)

                print(f"Saved: {article['title']}")

            except Exception as error:
                print(f"Failed: {url}")
                print(f"Reason: {error}")

            await asyncio.sleep(DELAY_SECONDS)

        print(
            f"Progress: {len(completed_urls)} / "
            f"{len(article_urls)}"
        )

    print("Scraping run finished.")


if __name__ == "__main__":
    asyncio.run(scrape_all_articles())
