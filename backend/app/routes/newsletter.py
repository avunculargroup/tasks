 from fastapi import APIRouter, HTTPException, status

 from app.models.newsletter import (
     GenerateNewsletterRequest,
     GenerateNewsletterResponse,
     NewsletterDraft,
 )
 from app.services.pipeline import NewsletterPipeline

 router = APIRouter(prefix="/api/newsletter", tags=["newsletter"])
 pipeline = NewsletterPipeline()


 @router.post(
     "/generate",
     response_model=GenerateNewsletterResponse,
     status_code=status.HTTP_201_CREATED,
 )
 async def generate_newsletter(request: GenerateNewsletterRequest) -> GenerateNewsletterResponse:
     try:
         return await pipeline.run(request)
     except ValueError as exc:
         raise HTTPException(status_code=400, detail=str(exc)) from exc
     except Exception as exc:  # pragma: no cover - safety net
         raise HTTPException(status_code=500, detail=str(exc)) from exc


 @router.get("/drafts", response_model=list[NewsletterDraft])
 async def list_recent_drafts(limit: int = 5) -> list[NewsletterDraft]:
     return await pipeline.storage.list_drafts(limit)
