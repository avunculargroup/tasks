 import asyncio
 import json
 from pathlib import Path
 from typing import Iterable, List, Sequence

 import httpx
 from pydantic import HttpUrl

 from app.models.newsletter import Article


 class BaseArticleSource:
     async def fetch(self, topics: Sequence[str], limit: int = 20) -> List[Article]:
         raise NotImplementedError


 class NewsAPIArticleSource(BaseArticleSource):
     API_URL = "https://newsapi.org/v2/everything"

     def __init__(self, api_key: str | None):
         self.api_key = api_key

     async def fetch(self, topics: Sequence[str], limit: int = 20) -> List[Article]:
         if not self.api_key:
             return []

         query = " OR ".join(topics) if topics else "automation"
         params = {
             "q": query,
             "pageSize": min(limit, 100),
             "language": "en",
             "sortBy": "publishedAt",
         }
         headers = {"X-Api-Key": self.api_key}

         async with httpx.AsyncClient(timeout=15.0) as client:
             response = await client.get(self.API_URL, params=params, headers=headers)
             response.raise_for_status()
             payload = response.json()

         articles: List[Article] = []
         for item in payload.get("articles", []):
             try:
                 articles.append(
                     Article(
                         title=item["title"],
                         url=item["url"],
                         source=item.get("source", {}).get("name", "NewsAPI"),
                         description=item.get("description"),
                         content=item.get("content"),
                         image_url=item.get("urlToImage"),
                     )
                 )
             except Exception:
                 # Skip malformed entries but keep the pipeline running.
                 continue
         return articles


 class SampleArticleSource(BaseArticleSource):
     """Local JSON file used when API keys are missing."""

     def __init__(self, data_path: Path):
         self.data_path = data_path

     async def fetch(self, topics: Sequence[str], limit: int = 20) -> List[Article]:
         if not self.data_path.exists():
             return []

         records = json.loads(self.data_path.read_text())
         articles: List[Article] = []
         for record in records[:limit]:
             record.setdefault("source", "SampleData")
             articles.append(Article(**record))
         return articles


 async def gather_articles(
     sources: Iterable[BaseArticleSource],
     topics: Sequence[str],
     limit: int,
 ) -> List[Article]:
     """Fetch and merge articles across all configured sources."""

     results = await asyncio.gather(
         *[source.fetch(topics, limit=limit) for source in sources],
         return_exceptions=True,
     )

     merged: List[Article] = []
     seen: set[HttpUrl] = set()

     for result in results:
         if isinstance(result, Exception):
             continue
         for article in result:
             if article.url in seen:
                 continue
             seen.add(article.url)
             merged.append(article)

     return merged
