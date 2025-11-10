from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.services.notification_service import (
    get_user_notifications, mark_notification_as_read, mark_all_notifications_as_read,
    delete_notification, get_notification_settings, update_notification_settings,
    add_fcm_token, remove_fcm_token
)
from app.schemas.notification import (
    NotificationListResponse, NotificationSettingsResponse,
    NotificationSettingsUpdateRequest, MarkAsReadRequest, MarkAllAsReadRequest
)

router = APIRouter()

@router.get("/notifications", response_model=NotificationListResponse)
def get_notifications(
    page: int = 1,
    page_size: int = 20,
    unread_only: bool = False,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get notifications for the current user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = get_user_notifications(db, user_id, page, page_size, unread_only)
        
        return NotificationListResponse(
            notifications=result["notifications"],
            total_count=result["total_count"],
            page=result["page"],
            page_size=result["page_size"],
            has_next=result["has_next"],
            has_previous=result["has_previous"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve notifications"
        )

@router.put("/notifications/{notification_id}/read")
def mark_as_read(
    notification_id: int,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Mark a notification as read
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        success = mark_notification_as_read(db, user_id, notification_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        return {"message": "Notification marked as read", "success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark notification as read"
        )

@router.put("/notifications/read-all")
def mark_all_as_read(
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Mark all notifications as read
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        count = mark_all_notifications_as_read(db, user_id)
        
        return {
            "message": f"{count} notifications marked as read",
            "success": True,
            "count": count
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to mark all notifications as read"
        )

@router.delete("/notifications/{notification_id}")
def delete_notification_endpoint(
    notification_id: int,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Delete a notification
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        success = delete_notification(db, user_id, notification_id)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found"
            )
        
        return {"message": "Notification deleted", "success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete notification"
        )

@router.get("/notifications/settings", response_model=NotificationSettingsResponse)
def get_notification_settings_endpoint(
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get notification settings for the current user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        settings = get_notification_settings(db, user_id)
        
        return settings
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve notification settings"
        )

@router.put("/notifications/settings", response_model=NotificationSettingsResponse)
def update_notification_settings_endpoint(
    settings_data: NotificationSettingsUpdateRequest,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Update notification settings for the current user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        settings = update_notification_settings(db, user_id, settings_data.dict(exclude_unset=True))
        
        return settings
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update notification settings"
        )

@router.post("/notifications/fcm-token")
def add_fcm_token_endpoint(
    token: str,
    device_type: str,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Add or update FCM token for push notifications
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        fcm_token = add_fcm_token(db, user_id, token, device_type)
        
        return {
            "message": "FCM token added successfully",
            "success": True,
            "token_id": fcm_token.id
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add FCM token"
        )

@router.delete("/notifications/fcm-token")
def remove_fcm_token_endpoint(
    token: str,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Remove FCM token (mark as inactive)
    """
    try:
        success = remove_fcm_token(db, token)
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="FCM token not found"
            )
        
        return {"message": "FCM token removed", "success": True}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove FCM token"
        )