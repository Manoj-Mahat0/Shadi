from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.services.match_service import (
    like_profile, get_user_matches, get_match_details, 
    unmatch, undo_like, send_message, get_user_notifications,
    mark_notification_as_read
)
from app.schemas.discovery import LikeRequest, LikeResponse
from app.schemas.chat import (
    MatchResponse, MatchesResponse, MatchDetailResponse, 
    UnmatchResponse, MessageCreate, MessageResponse,
    NotificationResponse
)

router = APIRouter()
security = HTTPBearer()

# Simple authentication function for demonstration
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Simplified authentication function for demonstration
    In a real implementation, this would validate the JWT token
    """
    # This is just for demonstration - in production, implement proper JWT validation
    # Import what we need inside the function to avoid circular imports
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
    
    # Return a mock user for demonstration purposes
    class MockUser:
        def __init__(self):
            self.id = 1
            self.email = "test@example.com"
            self.full_name = "Test User"
    
    return MockUser()

@router.post("/discover/like", response_model=LikeResponse)
def like_user_profile(
    like_request: LikeRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Like a user profile
    """
    try:
        result = like_profile(db, current_user.id, like_request.liked_user_id)
        return LikeResponse(
            message=result["message"],
            is_match=result["is_match"],
            success=True
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to like profile"
        )

@router.get("/matches", response_model=MatchesResponse)
def get_all_matches(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get all matches for the current user
    """
    try:
        result = get_user_matches(db, current_user.id, page, page_size)
        
        return MatchesResponse(
            matches=result["matches"],
            total_count=result["total_count"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve matches"
        )

@router.get("/matches/{match_id}", response_model=MatchDetailResponse)
def get_match_details_endpoint(
    match_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get details of a specific match
    """
    try:
        result = get_match_details(db, match_id, current_user.id)
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Match not found or you're not part of this match"
            )
        
        return MatchDetailResponse(
            id=result["match"].id,
            user1_id=result["match"].user1_id,
            user2_id=result["match"].user2_id,
            created_at=result["match"].created_at,
            chat=result["chat"],
            messages=result["messages"]
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve match details"
        )

@router.delete("/matches/{match_id}", response_model=UnmatchResponse)
def unmatch_user(
    match_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Unmatch a user (delete match)
    """
    try:
        unmatch(db, match_id, current_user.id)
        
        return UnmatchResponse(
            message="Successfully unmatched user",
            success=True
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to unmatch user"
        )

@router.post("/messages", response_model=MessageResponse)
def send_chat_message(
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Send a message in a chat
    """
    try:
        message = send_message(db, current_user.id, message_data.chat_id, message_data.content)
        return message
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )

@router.get("/notifications", response_model=List[NotificationResponse])
def get_user_notifications_endpoint(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get notifications for the current user
    """
    try:
        result = get_user_notifications(db, current_user.id, page, page_size)
        return result["notifications"]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve notifications"
        )

@router.put("/notifications/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_as_read_endpoint(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Mark a notification as read
    """
    try:
        result = mark_notification_as_read(db, notification_id, current_user.id)
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        return result
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark notification as read"
        )