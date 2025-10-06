import asyncio
import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.executors.asyncio import AsyncIOExecutor
from sqlalchemy.orm import Session

from .scraper_service import ScraperService
from .mistral_service import MistralService
from ..models.models import NewsItem, AIInsight, ProcessingLog
from ..utils.database import SessionLocal

class SchedulerService:
    def __init__(self):
        self.scheduler = None
        self.is_running = False
        self.setup_scheduler()
    
    def setup_scheduler(self):
        """Setup the APScheduler with proper configuration"""
        jobstores = {
            'default': SQLAlchemyJobStore(url='sqlite:///jobs.sqlite')
        }
        
        executors = {
            'default': AsyncIOExecutor()
        }
        
        job_defaults = {
            'coalesce': False,
            'max_instances': 1
        }
        
        self.scheduler = AsyncIOScheduler(
            jobstores=jobstores,
            executors=executors,
            job_defaults=job_defaults,
            timezone='UTC'
        )
    
    async def start(self):
        """Start the scheduler"""
        if not self.is_running:
            self.scheduler.start()
            self.is_running = True
            
            # Schedule the hourly job
            self.scheduler.add_job(
                func=self.scrape_and_process_job,
                trigger='interval',
                hours=1,
                id='hourly_scrape',
                name='Hourly News Scraping and Processing',
                replace_existing=True,
                next_run_time=datetime.utcnow() + timedelta(minutes=1)  # Run first job in 1 minute
            )
            
            logging.info("Scheduler started with hourly scraping job")
        
    async def stop(self):
        """Stop the scheduler"""
        if self.is_running:
            self.scheduler.shutdown()
            self.is_running = False
            logging.info("Scheduler stopped")
    
    async def scrape_and_process_job(self):
        """Main job that scrapes news and processes with AI"""
        job_start_time = datetime.utcnow()
        logging.info(f"Starting scheduled scrape and process job at {job_start_time}")
        
        db = SessionLocal()
        total_processed = 0
        
        try:
            # Initialize services
            scraper = ScraperService()
            mistral_service = MistralService()
            
            # Log job start
            process_log = ProcessingLog(
                source_name="all_sources",
                process_type="scraping",
                status="running",
                processing_date=job_start_time
            )
            db.add(process_log)
            db.commit()
            
            # Scrape all sites
            articles = await scraper.scrape_all_sites()
            logging.info(f"Scraped {len(articles)} articles from all sources")
            
            # Process each article
            for article_data in articles:
                try:
                    # Check if article already exists
                    existing = db.query(NewsItem).filter(NewsItem.url == article_data['url']).first()
                    if existing:
                        continue
                    
                    # Create news item
                    news_item = NewsItem(
                        title=article_data['title'],
                        url=article_data['url'],
                        content=article_data['content'],
                        source_name=article_data['source_name'],
                        source_url=article_data['source_url'],
                        published_date=article_data['published_date'],
                        category=article_data['category']
                    )
                    
                    db.add(news_item)
                    db.flush()  # Get the ID
                    
                    # Process with AI
                    try:
                        ai_analysis = mistral_service.analyze_tech_news(
                            title=news_item.title,
                            content=news_item.content or "",
                            source=news_item.source_name
                        )
                        
                        # Create AI insight
                        insight = AIInsight(
                            news_item_id=news_item.id,
                            integration_possibilities=ai_analysis.get('integration_possibilities', []),
                            tech_analysis=ai_analysis.get('tech_analysis', ''),
                            opportunity_score=ai_analysis.get('opportunity_score', 5),
                            relevant_niches=ai_analysis.get('relevant_niches', [])
                        )
                        
                        db.add(insight)
                        news_item.is_processed = True
                        total_processed += 1
                        
                        logging.info(f"Processed article: {news_item.title[:50]}...")
                        
                    except Exception as ai_error:
                        logging.error(f"Error processing article with AI: {ai_error}")
                        # Still save the news item without AI insights
                    
                    # Commit after each article to avoid losing progress
                    db.commit()
                    
                    # Add small delay to avoid overwhelming the AI service
                    await asyncio.sleep(1)
                    
                except Exception as article_error:
                    logging.error(f"Error processing article: {article_error}")
                    db.rollback()
                    continue
            
            # Update process log with success
            process_log.status = "success"
            process_log.items_processed = total_processed
            db.commit()
            
            job_end_time = datetime.utcnow()
            job_duration = (job_end_time - job_start_time).total_seconds()
            
            logging.info(f"Scheduled job completed successfully in {job_duration:.2f} seconds")
            logging.info(f"Total articles processed: {total_processed}")
            
        except Exception as e:
            logging.error(f"Error in scheduled job: {e}")
            
            # Update process log with failure
            if 'process_log' in locals():
                process_log.status = "failed"
                process_log.error_message = str(e)
                process_log.items_processed = total_processed
                db.commit()
            
        finally:
            db.close()
    
    async def trigger_manual_job(self):
        """Trigger a manual scrape job (for testing)"""
        logging.info("Triggering manual scrape job")
        await self.scrape_and_process_job()
    
    def get_job_status(self):
        """Get current scheduler status"""
        if not self.scheduler:
            return {"status": "not_initialized"}
        
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run_time": job.next_run_time.isoformat() if job.next_run_time else None,
                "trigger": str(job.trigger)
            })
        
        return {
            "status": "running" if self.is_running else "stopped",
            "jobs": jobs
        }

# Global scheduler instance
scheduler_service = SchedulerService()

async def start_scheduler():
    """Start the global scheduler"""
    await scheduler_service.start()

async def stop_scheduler():
    """Stop the global scheduler"""
    await scheduler_service.stop()

def get_scheduler():
    """Get the global scheduler instance"""
    return scheduler_service
