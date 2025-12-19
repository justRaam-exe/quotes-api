from pydantic import BaseModel, Field
from typing import Optional, List

class Quote(BaseModel):
    """Model untuk single quote"""
    id: int
    text: str = Field(..., alias='quote')
    author: str
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "text": "The only way to do great work is to love what you do.",
                "author": "Steve Jobs",
                "category": "inspirational"
            }
        }

class QuoteResponse(BaseModel):
    """Response model untuk single quote"""
    id: int
    text: str
    author:  str
    category: Optional[str] = None

class QuotesListResponse(BaseModel):
    """Response model untuk list quotes"""
    page: int
    per_page:  int
    total: int
    total_pages: int
    quotes: List[Quote]

class SearchResponse(BaseModel):
    """Response model untuk search"""
    keyword: str
    count: int
    quotes: List[Quote]

class AuthorResponse(BaseModel):
    """Response model untuk author search"""
    author:  str
    count: int
    quotes: List[Quote]

class AuthorsListResponse(BaseModel):
    """Response model untuk list of authors"""
    count: int
    authors: List[str]

class APIInfo(BaseModel):
    """API Information model"""
    total: int
    totalAuthors: int
    source: str
    lastUpdated:  str
    version: str
    endpoints: dict
    examples: dict