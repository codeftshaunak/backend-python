from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.v1.api import api_router
from app.middleware.current_week import CurrentWeekMiddleware

# Demo FastAPI app with all endpoints but without database connections
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Zeework API - Python FastAPI Backend (Demo Version with All Endpoints)"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(CurrentWeekMiddleware)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Welcome to Zeework API Server", "status": "running", "endpoints": "Available at /docs"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "API is running", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main_demo:app",
        host="0.0.0.0",
        port=settings.PORT,
        reload=settings.DEBUG
    )