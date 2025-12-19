import uvicorn
from app.main import app

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Starting Quotes API Server...")
    print("=" * 60)
    print()
    print("📍 Local URL:        http://localhost:8000")
    print("📚 Swagger Docs:    http://localhost:8000/docs")
    print("📖 ReDoc:            http://localhost:8000/redoc")
    print("🔍 API Info:        http://localhost:8000/api/info")
    print("🎲 Random Quote:    http://localhost:8000/api/random")
    print()
    print("=" * 60)
    print("Press CTRL+C to stop the server")
    print("=" * 60)
    print()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )