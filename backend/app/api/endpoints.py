from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from ..models.models import NewsItem, AIInsight, UserInteraction
from ..services.mistral_service import MistralService
from ..services.scraper_service import ScraperService  
from ..utils.database import get_db
from ..schemas.schemas import (
    NewsItemResponse, 
    FeedResponse, 
    StartWorkingRequest, 
    StartWorkingResponse,
    UserInteractionRequest
)

router = APIRouter()

@router.get("/", response_model=dict)
async def root():
    """Health check endpoint"""
    return {
        "message": "ScrollTech API is running",
        "version": "1.0.0",
        "status": "active"
    }

@router.get("/feed", response_model=FeedResponse)
async def get_feed(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, le=100),
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get the main feed of processed tech news with AI insights
    """
    try:
        # Build query
        query = db.query(NewsItem).filter(NewsItem.is_processed == True)
        
        if category:
            query = query.filter(NewsItem.category == category)
        
        # Order by published date (most recent first)
        query = query.order_by(NewsItem.published_date.desc())
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        news_items = query.offset(skip).limit(limit).all()
        
        # Transform to response format
        feed_items = []
        for item in news_items:
            # Get AI insights
            insight = db.query(AIInsight).filter(AIInsight.news_item_id == item.id).first()
            
            feed_items.append(NewsItemResponse(
                id=item.id,
                title=item.title,
                url=item.url,
                content=item.content or item.summary,
                source_name=item.source_name,
                published_date=item.published_date,
                category=item.category,
                ai_insights=insight.__dict__ if insight else None
            ))
        
        return FeedResponse(
            items=feed_items,
            total=total,
            skip=skip,
            limit=limit,
            has_more=skip + limit < total
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching feed: {str(e)}")

@router.post("/start-working", response_model=StartWorkingResponse)
async def start_working_on_it(
    request: StartWorkingRequest,
    db: Session = Depends(get_db)
):
    """
    Generate a detailed prompt when user clicks 'Start Working On It'
    """
    try:
        # Get the news item
        news_item = db.query(NewsItem).filter(NewsItem.id == request.news_item_id).first()
        if not news_item:
            raise HTTPException(status_code=404, detail="News item not found")
        
        # Get AI insight
        insight = db.query(AIInsight).filter(AIInsight.news_item_id == request.news_item_id).first()
        if not insight:
            raise HTTPException(status_code=404, detail="AI insight not found")
        
        # Generate work prompt using Mistral service
        mistral_service = MistralService()
        work_prompt = mistral_service.generate_work_prompt(
            news_title=news_item.title,
            selected_possibility=request.selected_possibility,
            tech_analysis=insight.tech_analysis
        )
        
        # Record user interaction
        interaction = UserInteraction(
            news_item_id=request.news_item_id,
            action_type="start_working",
            selected_possibility=request.selected_possibility,
            generated_prompt=work_prompt
        )
        db.add(interaction)
        db.commit()
        
        return StartWorkingResponse(
            success=True,
            prompt=work_prompt,
            message="Work prompt generated successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating work prompt: {str(e)}")

@router.post("/interaction")
async def record_interaction(
    request: UserInteractionRequest,
    db: Session = Depends(get_db)
):
    """
    Record user interactions (like, skip, etc.)
    """
    try:
        interaction = UserInteraction(
            news_item_id=request.news_item_id,
            action_type=request.action_type,
            selected_possibility=request.selected_possibility
        )
        db.add(interaction)
        db.commit()
        
        return {"success": True, "message": "Interaction recorded"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error recording interaction: {str(e)}")

@router.post("/scrape")
async def manual_scrape(db: Session = Depends(get_db)):
    """
    Manually trigger scraping and processing (for testing)
    """
    try:
        # Initialize services
        scraper = ScraperService()
        mistral_service = MistralService()
        
        # Scrape articles
        articles = await scraper.scrape_all_sites()
        
        processed_count = 0
        for article_data in articles:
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
                processed_count += 1
                
            except Exception as ai_error:
                print(f"Error processing with AI: {ai_error}")
                # Still save the news item without AI insights
                
        db.commit()
        
        return {
            "success": True,
            "message": f"Scraped and processed {processed_count} articles",
            "total_scraped": len(articles),
            "processed_count": processed_count
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error in manual scrape: {str(e)}")

@router.get("/stats")
async def get_stats(db: Session = Depends(get_db)):
    """
    Get application statistics
    """
    try:
        total_articles = db.query(NewsItem).count()
        processed_articles = db.query(NewsItem).filter(NewsItem.is_processed == True).count()
        recent_articles = db.query(NewsItem).filter(
            NewsItem.scraped_date >= datetime.utcnow() - timedelta(days=1)
        ).count()
        
        # Get source breakdown
        sources = db.query(NewsItem.source_name, db.func.count(NewsItem.id)).group_by(NewsItem.source_name).all()
        source_stats = {source: count for source, count in sources}
        
        return {
            "total_articles": total_articles,
            "processed_articles": processed_articles,
            "recent_articles": recent_articles,
            "processing_rate": processed_articles / total_articles if total_articles > 0 else 0,
            "sources": source_stats
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting stats: {str(e)}")

@router.get("/categories")
async def get_categories(db: Session = Depends(get_db)):
    """
    Get available categories
    """
    try:
        categories = db.query(NewsItem.category).distinct().all()
        return {"categories": [cat[0] for cat in categories if cat[0]]}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting categories: {str(e)}")
