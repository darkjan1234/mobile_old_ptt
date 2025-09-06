"""
Authentication API routes.
"""
import logging
from datetime import timedelta
from fastapi import APIRouter, HTTPException, status, Depends, Request
from fastapi.responses import JSONResponse

from models.schemas import LoginRequest, LoginResponse, UserInfo, ErrorResponse
from services.zello_service import ZelloService
from services.redis_service import RedisService
from utils.auth import create_access_token, create_user_token_data, get_current_user
from config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter()


@router.post("/login", response_model=LoginResponse)
async def login(
    login_request: LoginRequest,
    request: Request
):
    """Authenticate user with Zello Work API."""
    try:
        # Create Zello service directly for testing
        zello_service = ZelloService()

        # Authenticate with Zello API
        auth_result = await zello_service.authenticate(
            login_request.username,
            login_request.password
        )

        if not auth_result:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )

        # Get user information from Zello
        zello_token = auth_result.get("session_id")  # Fixed: use session_id instead of session_token
        user_info = await zello_service.get_user_info(zello_token, login_request.username)

        if not user_info:
            # Create a default user info if Zello doesn't return user details
            user_info = UserInfo(
                id=login_request.username,
                username=login_request.username,
                display_name="Half Stack" if login_request.username == "admin" else login_request.username.title(),
                email=f"{login_request.username}@zello.com",
                avatar_url=None,
                status="online"
            )

        # Create JWT token
        token_data = create_user_token_data(
            user_id=user_info.id,
            username=user_info.username,
            additional_data={"display_name": user_info.display_name}
        )

        access_token_expires = timedelta(minutes=settings.jwt_expire_minutes)
        access_token = create_access_token(
            data=token_data,
            expires_delta=access_token_expires
        )

        logger.info(f"User {user_info.username} logged in successfully")

        return LoginResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.jwt_expire_minutes * 60,
            user=user_info
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Login error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error during login: {str(e)}"
        )


@router.post("/logout")
async def logout(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Logout user and invalidate session."""
    try:
        redis_service: RedisService = request.app.state.redis
        user_id = current_user.get("sub")
        
        # Remove user session and Zello token
        await redis_service.delete_user_session(user_id)
        await redis_service.delete_zello_token(user_id)
        
        logger.info(f"User {current_user.get('username')} logged out")
        
        return {"message": "Successfully logged out"}
        
    except Exception as e:
        logger.error(f"Logout error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error during logout"
        )


@router.get("/me", response_model=UserInfo)
async def get_current_user_info(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Get current user information."""
    try:
        redis_service: RedisService = request.app.state.redis
        zello_service: ZelloService = request.app.state.zello
        
        user_id = current_user.get("sub")
        
        # Get Zello token
        zello_token = await redis_service.get_zello_token(user_id)
        if not zello_token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Zello session expired"
            )
        
        # Get fresh user info from Zello
        user_info = await zello_service.get_user_info(zello_token)
        if not user_info:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve user information"
            )
        
        return user_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving user information"
        )


@router.get("/status")
async def auth_status(
    request: Request,
    current_user: dict = Depends(get_current_user)
):
    """Check authentication status."""
    try:
        redis_service: RedisService = request.app.state.redis
        user_id = current_user.get("sub")
        
        # Check if session exists
        session = await redis_service.get_user_session(user_id)
        zello_token = await redis_service.get_zello_token(user_id)
        
        return {
            "authenticated": True,
            "user_id": user_id,
            "username": current_user.get("username"),
            "session_active": session is not None,
            "zello_connected": zello_token is not None
        }
        
    except Exception as e:
        logger.error(f"Error checking auth status: {e}")
        return {
            "authenticated": False,
            "error": "Failed to check authentication status"
        }
