 import json
 from typing import Any, Dict, List, Optional, Sequence

 import httpx

 from app.models.newsletter import Article


 class OpenRouterClient:
     API_URL = "https://openrouter.ai/api/v1/chat/completions"

     def __init__(self, api_key: Optional[str], model: str = "gpt-4o-mini"):
         self.api_key = api_key
         self.model = model

     async def _chat(
         self,
         messages: Sequence[Dict[str, Any]],
         tools: Optional[List[Dict[str, Any]]] = None,
     ) -> Optional[Dict[str, Any]]:
         if not self.api_key:
             return None

         headers = {
             "Authorization": f"Bearer {self.api_key}",
             "HTTP-Referer": "https://localhost",
             "X-Title": "Newsletter Automation",
             "Content-Type": "application/json",
         }
         payload: Dict[str, Any] = {
             "model": self.model,
             "messages": list(messages),
             "temperature": 0.4,
         }
         if tools:
             payload["tools"] = tools

         async with httpx.AsyncClient(timeout=45.0) as client:
             response = await client.post(self.API_URL, headers=headers, json=payload)
             response.raise_for_status()
             return response.json()

     async def select_top_articles(
         self, articles: Sequence[Article], topics: Sequence[str], max_items: int
     ) -> List[Article]:
         if not articles:
             return []

         if not self.api_key:
             return list(articles)[:max_items]

         article_digest = "\n".join(
             f"- {idx+1}. {article.title} :: {article.description or ''}"
             for idx, article in enumerate(articles)
         )
         prompt = (
             "Pick the most relevant articles for the weekly newsletter.\n"
             f"Topics of interest: {', '.join(topics)}.\n"
             "Return JSON with an array `selected` containing `index` (1-based) and `reason`."
         )
         result = await self._chat(
             [
                 {"role": "system", "content": "You rank news for an automation newsletter."},
                 {"role": "user", "content": prompt + "\n\nArticles:\n" + article_digest},
             ]
         )
         if not result:
             return list(articles)[:max_items]

         content = result["choices"][0]["message"]["content"]
         try:
             parsed = json.loads(content)
             indices = [item["index"] - 1 for item in parsed.get("selected", [])]
             ranked = [articles[i] for i in indices if 0 <= i < len(articles)]
             if ranked:
                 return ranked[:max_items]
         except Exception:
             pass
         return list(articles)[:max_items]

     async def summarise_article(self, article: Article, brand_voice_prompt: str) -> Dict[str, str]:
         if not article.content and article.description:
             article.content = article.description

         if not self.api_key or not article.content:
             summary = (article.description or article.content or "")[:280] or "Summary unavailable."
             return {
                 "summary": summary,
                 "call_to_action": "Read the full story →",
             }

         prompt = (
             f"{brand_voice_prompt}\n\n"
             "Summarise the following article in <= 120 words, highlight why it matters "
             "for operators, and end with a short CTA.\n"
             "Respond as JSON with `summary` and `call_to_action` fields.\n"
             f"Article:\n{article.content}"
         )
        result = await self._chat(
            [
                {"role": "system", "content": "You turn articles into concise newsletter blurbs."},
                {"role": "user", "content": prompt},
            ]
        )
        if not result:
            return {
                "summary": article.description or article.content or "Summary unavailable.",
                "call_to_action": "Open the article →",
            }

        content = result["choices"][0]["message"]["content"]
        try:
            payload = json.loads(content)
            return {
                "summary": payload.get("summary", ""),
                "call_to_action": payload.get("call_to_action", "Dig in →"),
            }
        except Exception:
            return {
                "summary": content[:400],
                "call_to_action": "Dig in →",
            }
