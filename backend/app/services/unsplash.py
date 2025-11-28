 from typing import Optional

 import httpx

 from app.models.newsletter import ImageAsset


 class UnsplashClient:
     API_URL = "https://api.unsplash.com/search/photos"

     def __init__(self, access_key: Optional[str]):
         self.access_key = access_key

     async def find_image(self, query: str) -> Optional[ImageAsset]:
         if not self.access_key:
             return None

         params = {"query": query, "per_page": 1, "orientation": "landscape"}
         headers = {"Authorization": f"Client-ID {self.access_key}"}

         async with httpx.AsyncClient(timeout=15.0) as client:
             response = await client.get(self.API_URL, params=params, headers=headers)
             response.raise_for_status()
             data = response.json()

         if not data.get("results"):
             return None

         photo = data["results"][0]
         return ImageAsset(
             url=photo["urls"]["regular"],
             description=photo.get("description") or photo.get("alt_description"),
             author=photo.get("user", {}).get("name"),
             author_link=photo.get("user", {}).get("links", {}).get("html"),
             attribution=f"Photo by {photo.get('user', {}).get('name')} on Unsplash",
         )
