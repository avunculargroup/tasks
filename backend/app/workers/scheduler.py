 import asyncio
 from contextlib import asynccontextmanager

 from apscheduler.schedulers.asyncio import AsyncIOScheduler
 from apscheduler.triggers.cron import CronTrigger

 from app.config import get_settings
 from app.models.newsletter import GenerateNewsletterRequest
 from app.services.pipeline import NewsletterPipeline

 settings = get_settings()
 pipeline = NewsletterPipeline()
 scheduler = AsyncIOScheduler()


 async def run_scheduled_pipeline():
     request = GenerateNewsletterRequest(topics=settings.pipeline_default_topics, dry_run=True)
     await pipeline.run(request)


 def start_scheduler():
     trigger = CronTrigger.from_crontab(settings.pipeline_schedule_cron)
     scheduler.add_job(lambda: asyncio.create_task(run_scheduled_pipeline()), trigger=trigger)
     scheduler.start()
