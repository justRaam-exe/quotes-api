from fastapi import FastAPI, HTTPException, Query, Path
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from datetime import datetime
from typing import Optional, List
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models import (
    Quote, QuoteResponse, QuotesListResponse, 
    SearchResponse, AuthorResponse, AuthorsListResponse, APIInfo
)
from app.database import db

# Create FastAPI app
app = FastAPI(
    title="📚 Quotes API",
    description="""
    Professional REST API for inspirational quotes from Kaggle dataset.
    
    ## Features
    - 🎲 Random quotes
    - 🔍 Search by author or keyword
    - 📄 Pagination support
    - ⚡ Fast response (optimized for 10K quotes)
    - 🌐 CORS enabled
    
    Built with FastAPI + Python + Pandas
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi. json",
    contact={
        "name": "justRaam-exe",
        "url": "https://github.com/justRaam-exe"
    },
    license_info={
        "name": "MIT License"
    }
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== ROUTES ==========

@app.get("/", tags=["Root"])
async def root():
    """Welcome endpoint"""
    return {
        "message": "🎉 Welcome to Quotes API! ",
        "version": "1.0.0",
        "description": "Professional REST API for inspirational quotes",
        "totalQuotes": len(db.quotes),
        "documentation": {
            "swagger": "/docs",
            "redoc": "/redoc"
        },
        "quickStart": {
            "randomQuote": "/api/random",
            "apiInfo": "/api/info",
            "searchExample": "/api/search/life"
        }
    }

@app.get("/api/info", response_model=APIInfo, tags=["Information"])
async def get_api_info():
    """Get API information"""
    metadata = db.get_metadata()
    
    return {
        **metadata,
        "endpoints": {
            "info": "/api/info",
            "random": "/api/random",
            "randomMultiple": "/api/random/{count}",
            "allQuotes": "/api/quotes",
            "byId": "/api/quotes/{id}",
            "byAuthor": "/api/author/{name}",
            "search": "/api/search/{keyword}",
            "authors": "/api/authors"
        },
        "examples": {
            "randomQuote": "/api/random",
            "fiveQuotes": "/api/random/5",
            "searchAuthor": "/api/author/einstein",
            "searchText": "/api/search/life",
            "allAuthors": "/api/authors",
            "pagination": "/api/quotes? page=1&per_page=20"
        }
    }

@app.get("/api/random", response_model=QuoteResponse, tags=["Quotes"])
async def get_random_quote():
    """Get a single random quote"""
    quotes = db.get_random(1)
    if not quotes:
        raise HTTPException(status_code=404, detail="No quotes available")
    return quotes[0]

@app.get("/api/random/{count}", response_model=List[Quote], tags=["Quotes"])
async def get_random_quotes(count: int = Path(... , ge=1, le=100)):
    """
    Get multiple random quotes
    
    - **count**: Number of quotes to return (1-100)
    """
    quotes = db.get_random(count)
    if not quotes:
        raise HTTPException(status_code=404, detail="No quotes available")
    return quotes

@app.get("/api/quotes", response_model=QuotesListResponse, tags=["Quotes"])
async def get_all_quotes(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(50, ge=1, le=100, description="Items per page")
):
    """Get all quotes with pagination"""
    result = db.get_all(page, per_page)
    return result

@app.get("/api/quotes/{quote_id}", response_model=Quote, tags=["Quotes"])
async def get_quote_by_id(quote_id:  int = Path(..., ge=1)):
    """Get a specific quote by ID"""
    quote = db.get_by_id(quote_id)
    if not quote:
        raise HTTPException(
            status_code=404, 
            detail=f"Quote with ID {quote_id} not found"
        )
    return quote

@app.get("/api/author/{name}", response_model=AuthorResponse, tags=["Search"])
async def search_by_author(name: str = Path(..., min_length=1)):
    """Search quotes by author name"""
    quotes = db.search_by_author(name)
    return {
        "author": name,
        "count": len(quotes),
        "quotes": quotes
    }

@app.get("/api/search/{keyword}", response_model=SearchResponse, tags=["Search"])
async def search_quotes(keyword: str = Path(..., min_length=2)):
    """Search quotes by keyword in text or author"""
    quotes = db. search_by_text(keyword)
    return {
        "keyword": keyword,
        "count": len(quotes),
        "quotes": quotes
    }

@app.get("/api/authors", response_model=AuthorsListResponse, tags=["Search"])
async def get_all_authors():
    """Get list of all unique authors"""
    authors = db. get_all_authors()
    return {
        "count": len(authors),
        "authors": authors
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "quotes_loaded": len(db.quotes) > 0,
        "total_quotes": len(db.quotes),
        "total_authors": len(db.author_index),
        "timestamp": datetime.now().isoformat()
    }

@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={
            "error": "Not Found",
            "detail": str(exc. detail) if hasattr(exc, 'detail') else "Endpoint not found",
            "path": str(request.url)
        }
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred.  Please try again later."
        }
    )