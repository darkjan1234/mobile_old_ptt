"""
Simple test backend without Redis to test routes
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import get_settings
from api.routes import auth, channels, audio, websocket

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()

# Create FastAPI application
app = FastAPI(
    title="PTT System API - Test",
    description="Push-to-Talk system with Zello Work API integration",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "PTT System Backend - Test"}

# Include API routes
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(channels.router, prefix="/api/channels", tags=["channels"])
app.include_router(audio.router, prefix="/api/audio", tags=["audio"])
app.include_router(websocket.router, prefix="/ws", tags=["websocket"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "test_backend:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
