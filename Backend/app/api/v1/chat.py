from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm.session import Session
from typing import List
from app.database import get_db
from app.dependencies import get_current_user
from app.services.chat_service import (
    send_message, get_user_chats, get_chat_messages, 
    get_chat_timer_status, validate_message_content,
    send_typing_indicator
)
from app.schemas.chat import (
    MessageCreate, MessageResponse, ChatListResponse,
    ChatMessagesResponse, TimerStatusResponse,
    MessageValidateRequest, MessageValidateResponse,
    TypingIndicatorRequest
)

router = APIRouter()
@router.get("/chats", response_model=ChatListResponse)
def get_all_chats(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get all chats for the current user
    """
    try:
        result = get_user_chats(db, current_user.id, page, page_size)
        
        return ChatListResponse(
            chats=result["chats"],
            total_count=result["total_count"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve chats"
        )

@router.get("/chats/{chat_id}/messages", response_model=ChatMessagesResponse)
def get_chat_messages_endpoint(
    chat_id: int,
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get messages for a specific chat
    """
    try:
        result = get_chat_messages(db, chat_id, current_user.id, page, page_size)
        
        return ChatMessagesResponse(
            chat=result["chat"],
            messages=result["messages"]
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve messages"
        )

@router.post("/chats/{chat_id}/messages", response_model=MessageResponse)
def send_chat_message(
    chat_id: int,
    message_data: MessageCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Send a message in a chat
    """
    try:
        # Validate that chat_id in path matches chat_id in body
        if chat_id != message_data.chat_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chat ID in path must match chat ID in request body"
            )
        
        message, is_valid = send_message(db, current_user.id, chat_id, message_data.content)
        
        # If message validation failed, include warning in response headers
        # In a real implementation, you might want to handle this differently
        if not is_valid:
            # This is just for demonstration - in practice, you might want to 
            # return a different response structure or use a different HTTP status
            pass
        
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

@router.post("/chats/{chat_id}/messages/validate", response_model=MessageValidateResponse)
def validate_message(
    chat_id: int,
    validate_request: MessageValidateRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Pre-validate a message for prohibited content
    """
    try:
        # Validate that chat_id in path matches chat_id in body
        if chat_id != validate_request.chat_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chat ID in path must match chat ID in request body"
            )
        
        result = validate_message_content(db, current_user.id, chat_id, validate_request.content)
        
        return MessageValidateResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to validate message"
        )

@router.get("/chats/{chat_id}/timer", response_model=TimerStatusResponse)
def get_chat_timer(
    chat_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get timer status for a chat
    """
    try:
        result = get_chat_timer_status(db, chat_id)
        
        return TimerStatusResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve timer status"
        )

@router.post("/chats/{chat_id}/typing")
def send_typing_indicator_endpoint(
    chat_id: int,
    typing_request: TypingIndicatorRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Send typing indicator
    """
    try:
        # Validate that chat_id in path matches chat_id in body
        if chat_id != typing_request.chat_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Chat ID in path must match chat ID in request body"
            )
        
        success = send_typing_indicator(db, current_user.id, chat_id, typing_request.is_typing)
        
        if success:
            return {"message": "Typing indicator sent", "success": True}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send typing indicator"
            )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send typing indicator"
        )