 from datetime import datetime
 from pathlib import Path
 from typing import List, Optional, Sequence, Tuple

 from app.config import get_settings
 from app.models.newsletter import (
     GenerateNewsletterRequest,
     GenerateNewsletterResponse,
     ImageAsset,
     NewsletterDraft,
     NewsletterSection,
 )
 from app.services.article_sources import (
     NewsAPIArticleSource,
     SampleArticleSource,
     gather_articles,
 )
 from app.services.mailjet import MailjetClient
 from app.services.openrouter import OpenRouterClient
 from app.services.supabase import SupabaseService
 from app.services.template_renderer import TemplateRenderer
 from app.services.unsplash import UnsplashClient


class NewsletterPipeline:
    def __init__(self):
        self.settings = get_settings()
        project_root = Path(__file__).resolve().parents[2]
        sample_path = project_root / "sample_data/articles.json"
        drafts_store = project_root / "sample_data/drafts.json"
        self.article_sources = [
            NewsAPIArticleSource(self.settings.news_api_key),
            SampleArticleSource(sample_path),
        ]
        self.llm = OpenRouterClient(
            api_key=self.settings.openrouter_api_key,
            model=self.settings.openrouter_model,
        )
        self.unsplash = UnsplashClient(self.settings.unsplash_access_key)
        self.mailjet = MailjetClient(self.settings.mailjet_api_key, self.settings.mailjet_api_secret)
        template_dir = Path(__file__).parent.parent / "templates"
        self.renderer = TemplateRenderer(template_dir)
        self.storage = SupabaseService(
            url=str(self.settings.supabase_url) if self.settings.supabase_url else None,
            service_role_key=self.settings.supabase_service_role_key,
            local_store=drafts_store,
        )

    async def run(self, request: GenerateNewsletterRequest) -> GenerateNewsletterResponse:
         topics = self._normalize_topics(request.topics)
         articles = await gather_articles(self.article_sources, topics, limit=25)
         if not articles:
             raise ValueError("Unable to fetch articles from any source.")

         selected = await self.llm.select_top_articles(articles, topics, request.max_sections)
         sections = await self._build_sections(selected)
         subject = self._build_subject_line(topics)

         draft = NewsletterDraft(
             subject=subject,
             preheader="What mattered in automation this week",
             sections=sections,
             footer_note="Need a custom briefing for your team? Hit reply.",
             topics=topics,
         )

         hero = await self._resolve_hero_image(sections)
         draft.hero_image = hero
         html, text = self.renderer.render(draft)
         draft.generated_html = html
         draft.generated_text = text

         draft_id = await self.storage.save_draft(draft)
         draft.id = draft_id

         campaign_id = None
         if not request.dry_run and self.settings.mailjet_sender_email:
             campaign_id = await self.mailjet.create_campaign_draft(
                 draft,
                 sender_email=self.settings.mailjet_sender_email,
                 sender_name=self.settings.mailjet_sender_name,
                 contact_list_id=self.settings.mailjet_contact_list_id or "",
             )
             if campaign_id:
                 await self.mailjet.update_content(campaign_id, html=html, text=text)
                 if request.send_now:
                     await self.mailjet.send_campaign(campaign_id)

         return GenerateNewsletterResponse(draft=draft, mailjet_campaign_id=campaign_id, status="ok")

     async def _build_sections(self, articles) -> List[NewsletterSection]:
         sections: List[NewsletterSection] = []
         for article in articles:
             summary_data = await self.llm.summarise_article(article, self.settings.brand_voice_prompt)
             image = await self.unsplash.find_image(article.title)
             sections.append(
                 NewsletterSection(
                     title=article.title,
                     summary=summary_data["summary"],
                     call_to_action=summary_data.get("call_to_action"),
                     article_url=article.url,
                     image=image,
                 )
             )
         return sections

     async def _resolve_hero_image(self, sections: Sequence[NewsletterSection]) -> Optional[ImageAsset]:
         for section in sections:
             if section.image:
                 return section.image
         fallback = await self.unsplash.find_image("technology newsletter")
         return fallback

     def _build_subject_line(self, topics: Sequence[str]) -> str:
         human_topics = ", ".join(topics[:3])
         today = datetime.utcnow().strftime("%b %d")
         return f"{today} • {human_topics} roundup"

     def _normalize_topics(self, topics: Optional[Sequence[str]]) -> List[str]:
         if not topics:
             return self.settings.pipeline_default_topics
         return [topic.strip() for topic in topics if topic.strip()]
