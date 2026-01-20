from mcp.server.fastmcp import FastMCP
import httpx
from typing import Dict

mcp = FastMCP("news-server")
@mcp.tool()
async def get_latest_news(topic: str | None = None) -> list:
    """
    Get latest news.
    Optional topic filter (e.g., 'india', 'technology', 'business')
    """
    url = "https://news.knowivate.com/api/latest"

    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        data = resp.json()

    articles = data.get("articles", [])

    # Optional topic filtering
    if topic:
        topic = topic.lower()
        articles = [
            a for a in articles
            if topic in (a.get("title", "").lower()
                         + a.get("description", "").lower())
        ]

    # Return only clean, useful fields
    return [
        {
            "title": a.get("title"),
            "description": a.get("description"),
            "source": a.get("source"),
            "url": a.get("url"),
        }
        for a in articles[:5]   # limit results
    ]
if __name__ == "__main__":
    mcp.run()