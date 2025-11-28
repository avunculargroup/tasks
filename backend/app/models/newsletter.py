 from datetime import datetime
 from typing import Any, Dict, List, Optional

 from pydantic import BaseModel, Field, HttpUrl


 class TopicConfig(BaseModel):
     name: str
     keywords: List[str] = Field(default_factory=list)


 class Article(BaseModel):
     title: str
     url: HttpUrl
     source: str
     description: Optional[str] = None
     content: Optional[str] = None
     published_at: Optional[datetime] = None
     image_url: Optional[HttpUrl] = None
     score: Optional[float] = None
     metadata: Dict[str, Any] = Field(default_factory=dict)


 class ImageAsset(BaseModel):
     url: HttpUrl
     description: Optional[str] = None
     author: Optional[str] = None
     author_link: Optional[HttpUrl] = None
     attribution: Optional[str] = None


 class NewsletterSection(BaseModel):
     title: str
     summary: str
     article_url: HttpUrl
     image: Optional[ImageAsset] = None
     call_to_action: Optional[str] = None


 class NewsletterDraft(BaseModel):
     id: Optional[str] = None
     subject: str
     preheader: Optional[str] = None
     hero_image: Optional[ImageAsset] = None
     sections: List[NewsletterSection]
     footer_note: Optional[str] = None
     generated_html: Optional[str] = None
     generated_text: Optional[str] = None
     topics: List[str]
     created_at: datetime = Field(default_factory=datetime.utcnow)
     scheduled_for: Optional[datetime] = None
     metadata: Dict[str, Any] = Field(default_factory=dict)


 class GenerateNewsletterRequest(BaseModel):
     topics: Optional[List[str]] = None
     send_now: bool = False
     schedule_time: Optional[datetime] = None
     max_sections: int = Field(default=5, ge=1, le=10)
     dry_run: bool = Field(
         default=True,
         description="If True, pipeline runs without contacting Mailjet.",
     )


 class GenerateNewsletterResponse(BaseModel):
     draft: NewsletterDraft
     mailjet_campaign_id: Optional[int] = None
     status: str
