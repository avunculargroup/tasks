 import asyncio
 import json
 from pathlib import Path
 from typing import List, Optional
 from uuid import uuid4

 import httpx

 from app.models.newsletter import NewsletterDraft


 class SupabaseService:
     def __init__(self, url: Optional[str], service_role_key: Optional[str], local_store: Path):
         self.url = url
         self.service_role_key = service_role_key
         self.local_store = local_store
         self.local_store.parent.mkdir(parents=True, exist_ok=True)
         if not self.local_store.exists():
             self.local_store.write_text("[]")

     async def save_draft(self, draft: NewsletterDraft) -> str:
         payload = draft.model_dump()
         payload.setdefault("id", str(uuid4()))

         if self.url and self.service_role_key:
             headers = {
                 "apikey": self.service_role_key,
                 "Authorization": f"Bearer {self.service_role_key}",
                 "Content-Type": "application/json",
                 "Prefer": "return=minimal",
             }
             async with httpx.AsyncClient(timeout=20.0) as client:
                 response = await client.post(
                     f"{self.url}/rest/v1/newsletters",
                     headers=headers,
                     json=payload,
                 )
                 response.raise_for_status()
         else:
             await asyncio.to_thread(self._persist_locally, payload)
         return payload["id"]

     async def list_drafts(self, limit: int = 10) -> List[NewsletterDraft]:
         if self.url and self.service_role_key:
             headers = {
                 "apikey": self.service_role_key,
                 "Authorization": f"Bearer {self.service_role_key}",
             }
             params = {"select": "*", "order": "created_at.desc", "limit": str(limit)}
             async with httpx.AsyncClient(timeout=20.0) as client:
                 response = await client.get(
                     f"{self.url}/rest/v1/newsletters",
                     headers=headers,
                     params=params,
                 )
                 response.raise_for_status()
                 data = response.json()
                 return [NewsletterDraft(**item) for item in data]

         data = await asyncio.to_thread(self._read_local)
         return [NewsletterDraft(**item) for item in data[-limit:][::-1]]

     def _persist_locally(self, payload: dict) -> None:
         data = self._read_local()
         data.append(payload)
         self.local_store.write_text(json.dumps(data, indent=2))

     def _read_local(self):
         raw = self.local_store.read_text()
         if not raw:
             return []
         return json.loads(raw)
