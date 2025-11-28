 from functools import lru_cache
 from typing import List, Optional

 from pydantic import Field, HttpUrl
 from pydantic_settings import BaseSettings, SettingsConfigDict


 class Settings(BaseSettings):
     """Application configuration loaded from environment variables."""

     model_config = SettingsConfigDict(env_file="../.env", env_file_encoding="utf-8", extra="ignore")

     app_name: str = "Automated Newsletter API"
     environment: str = Field(default="local", description="Deployment environment name")

     # External services
     openrouter_api_key: Optional[str] = None
     openrouter_model: str = "gpt-4o-mini"
     news_api_key: Optional[str] = None
     unsplash_access_key: Optional[str] = None
     firecrawl_api_key: Optional[str] = None

     # Mailjet
     mailjet_api_key: Optional[str] = None
     mailjet_api_secret: Optional[str] = None
     mailjet_sender_email: Optional[str] = None
     mailjet_sender_name: str = "Newsletter Automation"
     mailjet_contact_list_id: Optional[str] = None

     # Supabase
     supabase_url: Optional[HttpUrl] = None
     supabase_service_role_key: Optional[str] = None

     # Frontend + callbacks
     frontend_base_url: str = "http://localhost:3000"

     # Prompting / defaults
     brand_voice_prompt: str = (
         "You are writing a concise weekly digest that sounds curious, optimistic "
         "and practical. Use clear sub-headings, bullet lists where helpful, "
         "and conclude with a short call-to-action."
     )
     pipeline_default_topics: List[str] = Field(default_factory=lambda: ["ai", "automation", "business"])
     pipeline_schedule_cron: str = "0 10 * * 1"  # Mondays 10:00

     class Config:
         env_file = "../.env"
         env_file_encoding = "utf-8"


 @lru_cache
 def get_settings() -> Settings:
     """Return cached settings instance."""

     return Settings()
