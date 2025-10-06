from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Dict, Any
from datetime import datetime

class NewsItemBase(BaseModel):
    title: str
    url: str
    content: Optional[str] = None
    source_name: str
    category: Optional[str] = None

class NewsItemResponse(NewsItemBase):
    id: int
    published_date: Optional[datetime]
    ai_insights: Optional[Dict[str, Any]] = None
    
    class Config:
        from_attributes = True

class FeedResponse(BaseModel):
    items: List[NewsItemResponse]
    total: int
    skip: int
    limit: int
    has_more: bool

class StartWorkingRequest(BaseModel):
    news_item_id: int
    selected_possibility: str

class StartWorkingResponse(BaseModel):
    success: bool
    prompt: str
    message: str

class UserInteractionRequest(BaseModel):
    news_item_id: int
    action_type: str  # 'like', 'skip', 'start_working'
    selected_possibility: Optional[str] = None

class AIInsightResponse(BaseModel):
    id: int
    news_item_id: int
    integration_possibilities: List[Dict[str, Any]]
    tech_analysis: str
    opportunity_score: int
    relevant_niches: List[str]
    generated_date: datetime
    
    class Config:
        from_attributes = True

class ScrapingStatsResponse(BaseModel):
    total_scraped: int
    processed_count: int
    success: bool
    message: str

class StatsResponse(BaseModel):
    total_articles: int
    processed_articles: int
    recent_articles: int
    processing_rate: float
    sources: Dict[str, int]
