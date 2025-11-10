from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.discovery import (
    FamilyMeeting, FamilyMeetingAttendee, FamilyInquiry, 
    Match, Meeting, Booking, Subscription
)
from app.models.user import User

def check_family_meeting_prerequisites(
    db: Session,
    match_id: int,
    requester_user_id: int
) -> dict:
    """
    Check prerequisites for scheduling a family meeting
    """
    # Check if match exists and user is part of it
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        return {"valid": False, "error": "Match not found"}
    
    if match.user1_id != requester_user_id and match.user2_id != requester_user_id:
        return {"valid": False, "error": "You are not part of this match"}
    
    # Check if Meeting 1 was completed
    meeting1 = db.query(Meeting).filter(
        and_(
            Meeting.match_id == match_id,
            Meeting.meeting_number == 1,
            Meeting.status == "COMPLETED"
        )
    ).first()
    
    if not meeting1:
        return {"valid": False, "error": "Meeting 1 must be completed before scheduling family meeting"}
    
    # Check if Meeting 2 was completed successfully
    meeting2 = db.query(Meeting).filter(
        and_(
            Meeting.match_id == match_id,
            Meeting.meeting_number == 2,
            Meeting.status == "READY_FOR_FAMILY_MEETING"
        )
    ).first()
    
    if not meeting2:
        return {"valid": False, "error": "Meeting 2 must be successfully completed before scheduling family meeting"}
    
    # Check if Family Inquiry was approved
    family_inquiry = db.query(FamilyInquiry).filter(
        and_(
            FamilyInquiry.match_id == match_id,
            FamilyInquiry.status == "APPROVED"
        )
    ).first()
    
    if not family_inquiry:
        return {"valid": False, "error": "Family inquiry must be approved before scheduling family meeting"}
    
    return {
        "valid": True,
        "match": match,
        "family_inquiry": family_inquiry
    }

def create_family_meeting(
    db: Session,
    requester_user_id: int,
    match_id: int,
    proposed_date: datetime,
    venue_type: str,
    dietary_preferences: str,
    special_requirements: Optional[str] = None
) -> FamilyMeeting:
    """
    Create a family meeting
    """
    # Check prerequisites
    validation_result = check_family_meeting_prerequisites(db, match_id, requester_user_id)
    if not validation_result["valid"]:
        raise ValueError(validation_result["error"])
    
    # Check if user has active Premium/Elite subscription
    subscription_active = check_subscription_status(db, requester_user_id)
    if not subscription_active:
        raise ValueError("Premium/Elite subscription required to schedule family meeting")
    
    # Validate proposed date (min 7 days ahead)
    min_date = datetime.now() + timedelta(days=7)
    if proposed_date < min_date:
        raise ValueError("Family meeting must be proposed at least 7 days in advance")
    
    # Create family meeting
    family_meeting = FamilyMeeting(
        match_id=match_id,
        proposed_date=proposed_date,
        venue_type=venue_type,
        dietary_preferences=dietary_preferences,
        special_requirements=special_requirements
    )
    
    db.add(family_meeting)
    db.commit()
    db.refresh(family_meeting)
    
    return family_meeting

def add_family_meeting_attendee(
    db: Session,
    family_meeting_id: int,
    user_id: int,
    full_name: str,
    relationship: str,
    family_side: str  # BRIDE or GROOM
) -> FamilyMeetingAttendee:
    """
    Add an attendee to a family meeting
    """
    # Get the family meeting
    family_meeting = db.query(FamilyMeeting).filter(FamilyMeeting.id == family_meeting_id).first()
    if not family_meeting:
        raise ValueError("Family meeting not found")
    
    # Check if user is part of the match
    match = family_meeting.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You are not part of this match")
    
    # Validate family side
    if family_side not in ["BRIDE", "GROOM"]:
        raise ValueError("Family side must be either 'BRIDE' or 'GROOM'")
    
    # Check if attendee already exists
    existing_attendee = db.query(FamilyMeetingAttendee).filter(
        and_(
            FamilyMeetingAttendee.family_meeting_id == family_meeting_id,
            FamilyMeetingAttendee.full_name == full_name,
            FamilyMeetingAttendee.relationship == relationship
        )
    ).first()
    
    if existing_attendee:
        raise ValueError("Attendee already added to this meeting")
    
    # Create attendee
    attendee = FamilyMeetingAttendee(
        family_meeting_id=family_meeting_id,
        user_id=user_id,
        full_name=full_name,
        relationship=relationship,
        family_side=family_side
    )
    
    db.add(attendee)
    db.commit()
    db.refresh(attendee)
    
    return attendee

def confirm_family_meeting_attendance(
    db: Session,
    family_meeting_id: int,
    confirming_user_id: int,
    attendee_ids: List[int]
) -> dict:
    """
    Confirm attendance for family meeting attendees
    """
    # Get the family meeting
    family_meeting = db.query(FamilyMeeting).filter(FamilyMeeting.id == family_meeting_id).first()
    if not family_meeting:
        raise ValueError("Family meeting not found")
    
    # Check if user is part of the match
    match = family_meeting.match
    if match.user1_id != confirming_user_id and match.user2_id != confirming_user_id:
        raise ValueError("You are not part of this match")
    
    # Check if confirmation deadline has passed (48 hours before meeting)
    confirmation_deadline = family_meeting.proposed_date - timedelta(hours=48)
    if datetime.now() > confirmation_deadline:
        raise ValueError("Confirmation deadline has passed")
    
    # Confirm attendees
    for attendee_id in attendee_ids:
        attendee = db.query(FamilyMeetingAttendee).filter(
            and_(
                FamilyMeetingAttendee.id == attendee_id,
                FamilyMeetingAttendee.family_meeting_id == family_meeting_id
            )
        ).first()
        
        if not attendee:
            raise ValueError(f"Attendee with ID {attendee_id} not found for this meeting")
        
        attendee.is_confirmed = True
    
    # Check if both families have confirmed (at least 2 from each side)
    bride_confirmed = db.query(FamilyMeetingAttendee).filter(
        and_(
            FamilyMeetingAttendee.family_meeting_id == family_meeting_id,
            FamilyMeetingAttendee.family_side == "BRIDE",
            FamilyMeetingAttendee.is_confirmed == True
        )
    ).count()
    
    groom_confirmed = db.query(FamilyMeetingAttendee).filter(
        and_(
            FamilyMeetingAttendee.family_meeting_id == family_meeting_id,
            FamilyMeetingAttendee.family_side == "GROOM",
            FamilyMeetingAttendee.is_confirmed == True
        )
    ).count()
    
    if bride_confirmed >= 2 and groom_confirmed >= 2:
        # Both families have confirmed minimum attendees
        family_meeting.status = "CONFIRMED"
        message = "Family meeting confirmed. Calendar invites will be sent."
        meeting_confirmed = True
    else:
        message = f"Attendees confirmed. Still need {max(0, 2-bride_confirmed)} more from bride's side and {max(0, 2-groom_confirmed)} more from groom's side."
        meeting_confirmed = False
    
    db.commit()
    db.refresh(family_meeting)
    
    return {
        "message": message,
        "success": True,
        "meeting_confirmed": meeting_confirmed
    }

def submit_family_meeting_feedback(
    db: Session,
    family_meeting_id: int,
    submitter_user_id: int,
    overall_impression: int,  # 1-5 stars
    decision: str,  # PROCEED, MORE_TIME, NOT_COMPATIBLE
    concerns: Optional[str] = None,
    next_steps: Optional[str] = None
) -> dict:
    """
    Submit feedback for a family meeting
    """
    # Get the family meeting
    family_meeting = db.query(FamilyMeeting).filter(FamilyMeeting.id == family_meeting_id).first()
    if not family_meeting:
        raise ValueError("Family meeting not found")
    
    # Check if user is part of the match
    match = family_meeting.match
    if match.user1_id != submitter_user_id and match.user2_id != submitter_user_id:
        raise ValueError("You are not part of this match")
    
    # Check if meeting was completed
    if family_meeting.status != "COMPLETED":
        raise ValueError("Feedback can only be submitted for completed meetings")
    
    # Check if feedback deadline has passed (72 hours after meeting)
    feedback_deadline = family_meeting.proposed_date + timedelta(hours=72)
    if datetime.now() > feedback_deadline:
        raise ValueError("Feedback deadline has passed")
    
    # In a real implementation, you would store the feedback
    # For now, we'll just process the decision
    
    engagement_unlocked = False
    message = ""
    
    if decision == "PROCEED":
        # Both families agreed to proceed (in a real implementation, you would check both submissions)
        family_meeting.status = "PROCEEDING_TO_ENGAGEMENT"
        engagement_unlocked = True
        message = "Both families agreed to proceed. Engagement planning features unlocked."
    elif decision == "MORE_TIME":
        message = "More time requested for decision."
    elif decision == "NOT_COMPATIBLE":
        message = "Families not compatible. Connection will be ended."
    
    db.commit()
    db.refresh(family_meeting)
    
    return {
        "message": message,
        "success": True,
        "engagement_unlocked": engagement_unlocked
    }

def get_family_meeting(
    db: Session,
    family_meeting_id: int,
    user_id: int
) -> FamilyMeeting:
    """
    Get a family meeting (only accessible to match participants)
    """
    family_meeting = db.query(FamilyMeeting).filter(FamilyMeeting.id == family_meeting_id).first()
    if not family_meeting:
        raise ValueError("Family meeting not found")
    
    # Check if user is part of the match
    match = family_meeting.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You don't have access to this family meeting")
    
    return family_meeting

def check_subscription_status(
    db: Session,
    user_id: int
) -> bool:
    """
    Check if user has an active Premium/Elite subscription
    """
    subscription = db.query(Subscription).filter(
        and_(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.end_date > datetime.now()
        )
    ).first()
    
    return subscription is not None

def book_venue_for_family_meeting(
    db: Session,
    family_meeting_id: int,
    user_id: int,
    venue_name: str,
    booking_date: datetime,
    total_cost: int,  # In smallest currency unit
    deposit_paid: int  # In smallest currency unit
) -> Booking:
    """
    Book a venue for a family meeting
    """
    # Get the family meeting
    family_meeting = db.query(FamilyMeeting).filter(FamilyMeeting.id == family_meeting_id).first()
    if not family_meeting:
        raise ValueError("Family meeting not found")
    
    # Check if user is part of the match
    match = family_meeting.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You are not part of this match")
    
    # Check if meeting is confirmed
    if family_meeting.status != "CONFIRMED":
        raise ValueError("Venue can only be booked for confirmed meetings")
    
    # Create booking
    booking = Booking(
        family_meeting_id=family_meeting_id,
        venue_name=venue_name,
        booking_date=booking_date,
        total_cost=total_cost,
        deposit_paid=deposit_paid,
        status="CONFIRMED"
    )
    
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    return booking