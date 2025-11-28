 from typing import Optional

 import httpx

 from app.models.newsletter import NewsletterDraft


 class MailjetClient:
     BASE_URL = "https://api.mailjet.com/v3/REST"

     def __init__(self, api_key: Optional[str], api_secret: Optional[str]):
         self.api_key = api_key
         self.api_secret = api_secret

     def _auth(self):
         if not (self.api_key and self.api_secret):
             raise RuntimeError("Mailjet credentials missing")
         return (self.api_key, self.api_secret)

     async def create_campaign_draft(
         self, draft: NewsletterDraft, sender_email: str, sender_name: str, contact_list_id: str
     ) -> Optional[int]:
         if not (self.api_key and self.api_secret and contact_list_id):
             return None

         payload = {
             "Locale": "en_US",
             "SenderEmail": sender_email,
             "SenderName": sender_name,
             "Subject": draft.subject,
             "ContactsListID": contact_list_id,
             "Title": draft.subject,
         }

         async with httpx.AsyncClient(timeout=20.0, auth=self._auth()) as client:
             response = await client.post(f"{self.BASE_URL}/campaigndraft", json=payload)
             response.raise_for_status()
             data = response.json()
             return data["Data"][0]["ID"]

     async def update_content(self, campaign_id: int, html: str, text: str) -> None:
         if not (self.api_key and self.api_secret):
             return

         payload = {"Html-part": html, "Text-part": text}
         async with httpx.AsyncClient(timeout=20.0, auth=self._auth()) as client:
             response = await client.post(
                 f"{self.BASE_URL}/campaigndraft/{campaign_id}/detailcontent",
                 json=payload,
             )
             response.raise_for_status()

     async def send_test(self, campaign_id: int, recipients: list[str]) -> None:
         if not (self.api_key and self.api_secret):
             return

         payload = {"Recipients": recipients}
         async with httpx.AsyncClient(timeout=20.0, auth=self._auth()) as client:
             response = await client.post(
                 f"{self.BASE_URL}/campaigndraft/{campaign_id}/test",
                 json=payload,
             )
             response.raise_for_status()

     async def send_campaign(self, campaign_id: int) -> None:
         if not (self.api_key and self.api_secret):
             return

         async with httpx.AsyncClient(timeout=20.0, auth=self._auth()) as client:
             response = await client.post(f"{self.BASE_URL}/campaigndraft/{campaign_id}/send")
             response.raise_for_status()
