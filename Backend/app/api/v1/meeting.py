from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.services.meeting_service import (
    create_meeting_request, respond_to_meeting_request, get_user_meetings,
    get_meeting_details, reschedule_meeting, cancel_meeting, handle_no_show
)
from app.schemas.discovery import (
    MeetingRequest, MeetingResponse, MeetingListResponse,
    MeetingRespondRequest, MeetingRespondResponse,
    MeetingRescheduleRequest, MeetingRescheduleResponse,
    MeetingCancelRequest, MeetingCancelResponse,
    MeetingDetailResponse
)

router = APIRouter()

@router.post("/meetings/request", response_model=MeetingResponse)
def request_meeting(
    meeting_request: MeetingRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Request a meeting with a matched user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        requester_user_id = 1  # Replace with current_user.id when auth is implemented
        
        meeting = create_meeting_request(
            db,
            requester_user_id,
            meeting_request.match_id,
            meeting_request.proposed_date,
            meeting_request.proposed_time,
            meeting_request.message
        )
        
        return meeting
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create meeting request"
        )

@router.put("/meetings/{meeting_id}/respond", response_model=MeetingRespondResponse)
def respond_to_meeting(
    meeting_id: int,
    respond_request: MeetingRespondRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Accept, reject, or counter-propose a meeting request
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        responder_user_id = 2  # Replace with current_user.id when auth is implemented
        
        result = respond_to_meeting_request(
            db,
            meeting_id,
            responder_user_id,
            respond_request.response,
            respond_request.response_message,
            respond_request.counter_proposal_date,
            respond_request.counter_proposal_time
        )
        
        return MeetingRespondResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to respond to meeting request"
        )

@router.get("/meetings", response_model=MeetingListResponse)
def get_meetings(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get all meetings for the current user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = get_user_meetings(db, user_id, page, page_size)
        
        return MeetingListResponse(
            meetings=result["meetings"],
            total_count=result["total_count"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve meetings"
        )

@router.get("/meetings/{meeting_id}", response_model=MeetingDetailResponse)
def get_meeting_details_endpoint(
    meeting_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get detailed information about a meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        meeting = get_meeting_details(db, meeting_id, user_id)
        
        # Include calendar event info if it exists
        calendar_event_info = None
        if meeting.calendar_event:
            calendar_event_info = {
                "id": meeting.calendar_event.id,
                "event_title": meeting.calendar_event.event_title,
                "start_datetime": meeting.calendar_event.start_datetime,
                "end_datetime": meeting.calendar_event.end_datetime,
                "location": meeting.calendar_event.location
            }
        
        return MeetingDetailResponse(
            id=meeting.id,
            match_id=meeting.match_id,
            requester_user_id=meeting.requester_user_id,
            responder_user_id=meeting.responder_user_id,
            meeting_number=meeting.meeting_number,
            proposed_date=meeting.proposed_date,
            proposed_time=meeting.proposed_time,
            location=meeting.location,
            message=meeting.message,
            status=meeting.status,
            response_message=meeting.response_message,
            counter_proposal_date=meeting.counter_proposal_date,
            counter_proposal_time=meeting.counter_proposal_time,
            counter_proposal_location=meeting.counter_proposal_location,
            created_at=meeting.created_at,
            updated_at=meeting.updated_at,
            calendar_event=calendar_event_info
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve meeting details"
        )

@router.put("/meetings/{meeting_id}/reschedule", response_model=MeetingRescheduleResponse)
def reschedule_meeting_endpoint(
    meeting_id: int,
    reschedule_request: MeetingRescheduleRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Reschedule a meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        requester_user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = reschedule_meeting(
            db,
            meeting_id,
            requester_user_id,
            reschedule_request.new_date,
            reschedule_request.new_time,
            reschedule_request.message
        )
        
        return MeetingRescheduleResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reschedule meeting"
        )

@router.post("/meetings/{meeting_id}/cancel", response_model=MeetingCancelResponse)
def cancel_meeting_endpoint(
    meeting_id: int,
    cancel_request: MeetingCancelRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Cancel a meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        requester_user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = cancel_meeting(
            db,
            meeting_id,
            requester_user_id,
            cancel_request.reason
        )
        
        return MeetingCancelResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel meeting"
        )