from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.services.family_inquiry_service import (
    create_family_inquiry, update_family_inquiry, suggest_changes_to_inquiry,
    approve_family_inquiry, get_family_inquiry, get_inquiry_revisions
)
from app.services.family_meeting_service import (
    create_family_meeting, add_family_meeting_attendee, confirm_family_meeting_attendance,
    submit_family_meeting_feedback, get_family_meeting, book_venue_for_family_meeting
)
from app.schemas.discovery import (
    FamilyInquiryCreate, FamilyInquiryUpdate, FamilyInquiryResponse,
    InquiryRevisionCreate, InquiryRevisionResponse, FamilyInquiryApproveResponse,
    FamilyMeetingCreate, FamilyMeetingAttendeeCreate, FamilyMeetingAttendeeResponse,
    FamilyMeetingResponse, FamilyMeetingConfirmRequest, FamilyMeetingConfirmResponse,
    FamilyMeetingFeedbackCreate, FamilyMeetingFeedbackResponse
)

router = APIRouter()

# Family Inquiry Endpoints

@router.post("/meetings/family-inquiry", response_model=FamilyInquiryResponse)
def create_family_inquiry_endpoint(
    inquiry_data: FamilyInquiryCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Create a family inquiry form
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        initiator_user_id = 1  # Replace with current_user.id when auth is implemented
        
        inquiry = create_family_inquiry(
            db,
            initiator_user_id,
            inquiry_data.match_id,
            inquiry_data.family_background,
            inquiry_data.financial_expectations,
            inquiry_data.living_arrangements,
            inquiry_data.career_plans,
            inquiry_data.children_planning,
            inquiry_data.religious_practices,
            inquiry_data.special_requirements
        )
        
        return inquiry
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create family inquiry"
        )

@router.put("/meetings/family-inquiry/{inquiry_id}", response_model=FamilyInquiryResponse)
def update_family_inquiry_endpoint(
    inquiry_id: int,
    update_data: FamilyInquiryUpdate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Update a family inquiry form
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        updater_user_id = 1  # Replace with current_user.id when auth is implemented
        
        inquiry = update_family_inquiry(
            db,
            inquiry_id,
            updater_user_id,
            update_data.family_background,
            update_data.financial_expectations,
            update_data.living_arrangements,
            update_data.career_plans,
            update_data.children_planning,
            update_data.religious_practices,
            update_data.special_requirements
        )
        
        return inquiry
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update family inquiry"
        )

@router.post("/meetings/family-inquiry/{inquiry_id}/suggest-changes", response_model=InquiryRevisionResponse)
def suggest_changes_endpoint(
    inquiry_id: int,
    revision_data: InquiryRevisionCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Suggest changes to a family inquiry
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        reviser_user_id = 1  # Replace with current_user.id when auth is implemented
        
        revision = suggest_changes_to_inquiry(
            db,
            inquiry_id,
            reviser_user_id,
            revision_data.changes_suggested,
            revision_data.comments
        )
        
        return revision
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to suggest changes to family inquiry"
        )

@router.post("/meetings/family-inquiry/{inquiry_id}/approve", response_model=FamilyInquiryApproveResponse)
def approve_family_inquiry_endpoint(
    inquiry_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Approve a family inquiry
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        approver_user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = approve_family_inquiry(
            db,
            inquiry_id,
            approver_user_id
        )
        
        return FamilyInquiryApproveResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to approve family inquiry"
        )

@router.get("/meetings/family-inquiry/{inquiry_id}", response_model=FamilyInquiryResponse)
def get_family_inquiry_endpoint(
    inquiry_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get a family inquiry
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        inquiry = get_family_inquiry(
            db,
            inquiry_id,
            user_id
        )
        
        return inquiry
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve family inquiry"
        )

@router.get("/meetings/family-inquiry/{inquiry_id}/revisions", response_model=List[InquiryRevisionResponse])
def get_inquiry_revisions_endpoint(
    inquiry_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get all revisions for a family inquiry
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        revisions = get_inquiry_revisions(
            db,
            inquiry_id,
            user_id
        )
        
        return revisions
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve inquiry revisions"
        )

# Family Meeting Endpoints

@router.post("/meetings/family-meeting", response_model=FamilyMeetingResponse)
def create_family_meeting_endpoint(
    meeting_data: FamilyMeetingCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Schedule a family meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        requester_user_id = 1  # Replace with current_user.id when auth is implemented
        
        meeting = create_family_meeting(
            db,
            requester_user_id,
            meeting_data.match_id,
            meeting_data.proposed_date,
            meeting_data.venue_type,
            meeting_data.dietary_preferences,
            meeting_data.special_requirements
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
            detail="Failed to schedule family meeting"
        )

@router.post("/meetings/family-meeting/{meeting_id}/attendee", response_model=FamilyMeetingAttendeeResponse)
def add_attendee_endpoint(
    meeting_id: int,
    attendee_data: FamilyMeetingAttendeeCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Add an attendee to a family meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        attendee = add_family_meeting_attendee(
            db,
            meeting_id,
            user_id,
            attendee_data.full_name,
            attendee_data.relationship,
            attendee_data.family_side
        )
        
        return attendee
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add attendee to family meeting"
        )

@router.put("/meetings/family-meeting/{meeting_id}/confirm", response_model=FamilyMeetingConfirmResponse)
def confirm_attendance_endpoint(
    meeting_id: int,
    confirm_data: FamilyMeetingConfirmRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Confirm attendance for family meeting attendees
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        confirming_user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = confirm_family_meeting_attendance(
            db,
            meeting_id,
            confirming_user_id,
            confirm_data.attendee_ids
        )
        
        return FamilyMeetingConfirmResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to confirm family meeting attendance"
        )

@router.post("/meetings/family-meeting/{meeting_id}/feedback", response_model=FamilyMeetingFeedbackResponse)
def submit_feedback_endpoint(
    meeting_id: int,
    feedback_data: FamilyMeetingFeedbackCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Submit feedback for a family meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        submitter_user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = submit_family_meeting_feedback(
            db,
            meeting_id,
            submitter_user_id,
            feedback_data.overall_impression,
            feedback_data.decision,
            feedback_data.concerns,
            feedback_data.next_steps
        )
        
        return FamilyMeetingFeedbackResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit family meeting feedback"
        )

@router.get("/meetings/family-meeting/{meeting_id}", response_model=FamilyMeetingResponse)
def get_family_meeting_endpoint(
    meeting_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get a family meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        meeting = get_family_meeting(
            db,
            meeting_id,
            user_id
        )
        
        # Include attendees in the response
        attendees = meeting.attendees
        
        return FamilyMeetingResponse(
            id=meeting.id,
            match_id=meeting.match_id,
            proposed_date=meeting.proposed_date,
            venue_type=meeting.venue_type,
            dietary_preferences=meeting.dietary_preferences,
            special_requirements=meeting.special_requirements,
            status=meeting.status,
            created_at=meeting.created_at,
            updated_at=meeting.updated_at,
            attendees=attendees
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve family meeting"
        )

@router.post("/meetings/family-meeting/{meeting_id}/book-venue")
def book_venue_endpoint(
    meeting_id: int,
    venue_name: str,
    booking_date: str,  # ISO format date string
    total_cost: int,
    deposit_paid: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Book a venue for a family meeting
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        from datetime import datetime
        booking_datetime = datetime.fromisoformat(booking_date)
        
        booking = book_venue_for_family_meeting(
            db,
            meeting_id,
            user_id,
            venue_name,
            booking_datetime,
            total_cost,
            deposit_paid
        )
        
        return {
            "message": "Venue booked successfully",
            "booking_id": booking.id,
            "status": booking.status
        }
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to book venue for family meeting"
        )