
import httpx
from lxml import etree

SITEMAP_URL = "https://support.brilliantdirectories.com/support/sitemap.xml"


async def fetch_sitemap() -> list[dict[str, str]]:
    """Fetch article URLs and their last-modified timestamps."""
    async with httpx.AsyncClient(
        timeout=30.0,
        follow_redirects=True,
        headers={"User-Agent": "BusinessLabsKnowledgeBrain/1.0"}
    ) as client:
        response = await client.get(SITEMAP_URL)
        response.raise_for_status()

    root = etree.fromstring(response.content)

    entries = []

    for url_element in root.xpath("//*[local-name()='url']"):
        loc = url_element.xpath(
            "./*[local-name()='loc']/text()"
        )
        lastmod = url_element.xpath(
            "./*[local-name()='lastmod']/text()"
        )

        if loc and "/support/solutions/articles/" in loc[0]:
            entries.append({
                "url": loc[0].strip(),
                "lastmod": lastmod[0].strip() if lastmod else "",
            })

    return entries
