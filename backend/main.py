"""
Main FastAPI application for the PTT System.
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from api.routes import auth, channels, audio, websocket
from services.redis_service import RedisService
from services.zello_service import ZelloService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting PTT System backend...")
    
    # Initialize Redis connection
    redis_service = RedisService()
    await redis_service.connect()
    app.state.redis = redis_service
    
    # Initialize Zello service
    zello_service = ZelloService()
    app.state.zello = zello_service
    
    logger.info("Backend startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down PTT System backend...")
    await redis_service.disconnect()
    logger.info("Backend shutdown complete")


# Create FastAPI application
app = FastAPI(
    title="PTT System API",
    description="Push-to-Talk system with Zello Work API integration",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "PTT System Backend"}


# Include API routes
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(channels.router, prefix="/api/channels", tags=["channels"])
app.include_router(audio.router, prefix="/api/audio", tags=["audio"])
app.include_router(websocket.router, prefix="/ws", tags=["websocket"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
