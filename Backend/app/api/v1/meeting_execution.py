from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.services.meeting_execution_service import (
    submit_meeting_feedback, get_feedback_status, get_user_feedback,
    send_meeting_reminders, handle_no_show_report
)
from app.schemas.discovery import (
    MeetingFeedbackRequest, MeetingFeedbackResponse,
    MeetingFeedbackStatusResponse, SubmitFeedbackResponse
)

router = APIRouter()

@router.post("/meetings/{meeting_id}/feedback", response_model=SubmitFeedbackResponse)
def submit_feedback(
    meeting_id: int,
    feedback_request: MeetingFeedbackRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Submit feedback for a meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = submit_meeting_feedback(
            db,
            meeting_id,
            user_id,
            feedback_request.rating,
            feedback_request.decision,
            feedback_request.comments,
            feedback_request.red_flags
        )
        
        return SubmitFeedbackResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit feedback"
        )

@router.get("/meetings/{meeting_id}/feedback-status", response_model=MeetingFeedbackStatusResponse)
def get_feedback_status_endpoint(
    meeting_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Check the feedback submission status for a meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        # In a real implementation, you would verify the user has access to this meeting
        # user_id = current_user.id
        
        status_result = get_feedback_status(db, meeting_id)
        
        return MeetingFeedbackStatusResponse(**status_result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get feedback status"
        )

@router.get("/meetings/{meeting_id}/feedback", response_model=List[MeetingFeedbackResponse])
def get_meeting_feedback(
    meeting_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get all feedback for a meeting (admin/privileged endpoint)
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        # In a real implementation, you would verify the user has access to this meeting
        # user_id = current_user.id
        
        # Get all feedback for this meeting
        from app.services.meeting_execution_service import get_meeting_feedback_list
        feedback_list = get_meeting_feedback_list(db, meeting_id)
        
        return feedback_list
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get meeting feedback"
        )

@router.post("/meetings/{meeting_id}/reminders")
def send_reminders(
    meeting_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Send meeting reminders (system endpoint)
    """
    try:
        # This would typically be called by a background task or cron job
        # For now, we'll allow manual triggering for testing
        
        result = send_meeting_reminders(db, meeting_id)
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send reminders"
        )

@router.post("/meetings/{meeting_id}/no-show")
def report_no_show(
    meeting_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Report a no-show for a meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        reporter_user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = handle_no_show_report(db, meeting_id, reporter_user_id)
        
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process no-show report"
        )