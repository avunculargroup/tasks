 from typing import Any, Dict, Optional

 import httpx


 class FirecrawlClient:
     """Thin wrapper around the Firecrawl API. Doubling as an MCP-like interface."""

     BASE_URL = "https://api.firecrawl.dev/v1"

     def __init__(self, api_key: Optional[str]):
         self.api_key = api_key

     async def scrape(self, url: str) -> Dict[str, Any]:
         if not self.api_key:
             return {}

         payload = {"url": url, "formats": ["markdown", "raw_html"], "wait": 3}
         headers = {"X-API-Key": self.api_key}

         async with httpx.AsyncClient(timeout=30.0) as client:
             response = await client.post(f"{self.BASE_URL}/scrape", json=payload, headers=headers)
             response.raise_for_status()
             return response.json()

     async def search(self, query: str) -> Dict[str, Any]:
         if not self.api_key:
             return {}

         payload = {"query": query, "limit": 5}
         headers = {"X-API-Key": self.api_key}

         async with httpx.AsyncClient(timeout=30.0) as client:
             response = await client.post(f"{self.BASE_URL}/search", json=payload, headers=headers)
             response.raise_for_status()
             return response.json()

     def tool_schemas(self) -> list[dict[str, Any]]:
         """Return OpenAI-style tool definitions so OpenRouter can call Firecrawl."""

         return [
             {
                 "type": "function",
                 "function": {
                     "name": "firecrawl_scrape",
                     "description": "Scrape a webpage and return markdown + HTML",
                     "parameters": {
                         "type": "object",
                         "properties": {
                             "url": {"type": "string", "description": "URL to scrape"},
                         },
                         "required": ["url"],
                     },
                 },
             },
             {
                 "type": "function",
                 "function": {
                     "name": "firecrawl_search",
                     "description": "Search the web via Firecrawl",
                     "parameters": {
                         "type": "object",
                         "properties": {
                             "query": {"type": "string"},
                         },
                         "required": ["query"],
                     },
                 },
             },
         ]
