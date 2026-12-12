
import httpx
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

HEADERS = {
    "User-Agent": "BusinessLabsKnowledgeBrain/1.0"
}

@retry(
    retry=retry_if_exception_type(httpx.RequestError),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    reraise=True,
)
async def scrape_article(url: str) -> dict:
    """Extract structured content from a Brilliant Directories article."""

    async with httpx.AsyncClient(
        timeout=30,
        follow_redirects=True,
        headers=HEADERS,
    ) as client:
        response = await client.get(url)
        response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")

    article = soup.find("article", id="article-body")

    if not article:
        raise ValueError(f"Article content not found: {url}")

    title_tag = article.find("h1")
    title = title_tag.get_text(" ", strip=True) if title_tag else "Untitled"

    # Remove the article's internal link label.
    for element in article.select(".the-article-link"):
        element.decompose()

    # Extract headings, paragraphs and lists in document order.
    content_parts = []

    for element in article.find_all(["h2", "h3", "p", "ul", "ol"]):
        text = element.get_text(" ", strip=True)

        if text:
            content_parts.append(text)

    # Extract instructional images.
    images = []

    for img in article.find_all("img"):
        src = img.get("src") or img.get("data-src")

        if not src:
            continue

        images.append({
            "alt": img.get("alt", "").strip(),
            "url": urljoin(str(response.url), src),
        })

    # Extract links to other support articles.
    links = []

    for link in article.find_all("a", href=True):
        href = urljoin(str(response.url), link["href"])
        text = link.get_text(" ", strip=True)

        if text:
            links.append({
                "title": text,
                "url": href,
            })

    return {
        "title": title,
        "url": str(response.url),
        "content": "\n\n".join(content_parts),
        "images": images,
        "links": links,
    }
