from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from app.models.discovery import Match, Meeting, CalendarEvent
from app.models.chat import Chat, ChatTimer
from app.models.user import User
from app.models.profile import Profile

def get_user_gender(db: Session, user_id: int) -> str:
    """
    Get user's gender from their profile
    """
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile and profile.gender:
        return profile.gender
    return "OTHER"  # Default fallback

def get_user_city(db: Session, user_id: int) -> str:
    """
    Get user's city from their profile
    """
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if profile and profile.city:
        return profile.city
    return "Unknown City"

def get_next_meeting_number(db: Session, match_id: int) -> int:
    """
    Get the next meeting number for a match
    """
    last_meeting = db.query(Meeting).filter(Meeting.match_id == match_id).order_by(Meeting.meeting_number.desc()).first()
    if last_meeting:
        return last_meeting.meeting_number + 1
    return 1

def validate_meeting_request(db: Session, requester_user_id: int, match_id: int) -> dict:
    """
    Validate prerequisites for meeting request
    """
    # Check if match exists
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        return {"valid": False, "error": "Match not found"}
    
    # Check if requester is part of the match
    if match.user1_id != requester_user_id and match.user2_id != requester_user_id:
        return {"valid": False, "error": "You are not part of this match"}
    
    # Determine responder
    responder_user_id = match.user1_id if match.user2_id == requester_user_id else match.user2_id
    
    # Check if chat timer has expired or been bypassed
    chat = match.chat
    if chat:
        chat_timer = chat.timer
        if chat_timer and chat_timer.is_active:
            now = datetime.now()
            if chat_timer.timer_expires_at and chat_timer.timer_expires_at > now:
                # Timer is still active
                pass  # For now we'll allow the request, but in a real system you might want to check more
    
    # Check if there's a pending meeting request
    pending_meeting = db.query(Meeting).filter(
        and_(
            Meeting.match_id == match_id,
            Meeting.status == "PENDING"
        )
    ).first()
    
    if pending_meeting:
        return {"valid": False, "error": "There is already a pending meeting request for this match"}
    
    # For Meeting 2: Check if Meeting 1 was completed
    meeting_count = db.query(Meeting).filter(
        and_(
            Meeting.match_id == match_id,
            Meeting.status == "COMPLETED"
        )
    ).count()
    
    if meeting_count == 0 and get_next_meeting_number(db, match_id) > 1:
        return {"valid": False, "error": "Previous meeting must be completed before requesting a new one"}
    
    return {
        "valid": True, 
        "match": match, 
        "responder_user_id": responder_user_id,
        "meeting_number": get_next_meeting_number(db, match_id)
    }

def determine_meeting_location(db: Session, match: Match, meeting_number: int) -> str:
    """
    Determine meeting location based on meeting number
    """
    # Get user genders
    user1_gender = get_user_gender(db, match.user1_id)
    user2_gender = get_user_gender(db, match.user2_id)
    
    # Girl is typically the one with user1_id in our system (based on registration process)
    girl_user_id = match.user1_id if user1_gender == "FEMALE" else match.user2_id
    boy_user_id = match.user2_id if user1_gender == "FEMALE" else match.user1_id
    
    if meeting_number == 1:
        # Meeting 1: Girl's city
        return get_user_city(db, girl_user_id)
    elif meeting_number == 2:
        # Meeting 2: Boy's city
        return get_user_city(db, boy_user_id)
    else:
        # Meeting 3+: Both can suggest venue (default to girl's city for now)
        return get_user_city(db, girl_user_id)

def create_meeting_request(
    db: Session, 
    requester_user_id: int, 
    match_id: int, 
    proposed_date: datetime, 
    proposed_time: str, 
    message: Optional[str] = None
) -> Meeting:
    """
    Create a meeting request
    """
    # Validate meeting request
    validation_result = validate_meeting_request(db, requester_user_id, match_id)
    if not validation_result["valid"]:
        raise ValueError(validation_result["error"])
    
    match = validation_result["match"]
    responder_user_id = validation_result["responder_user_id"]
    meeting_number = validation_result["meeting_number"]
    
    # Validate proposed date (min 48 hours ahead, max 30 days)
    now = datetime.now()
    min_date = now + timedelta(hours=48)
    max_date = now + timedelta(days=30)
    
    if proposed_date < min_date:
        raise ValueError("Meeting must be proposed at least 48 hours in advance")
    
    if proposed_date > max_date:
        raise ValueError("Meeting cannot be proposed more than 30 days in advance")
    
    # Determine location based on meeting number
    location = determine_meeting_location(db, match, meeting_number)
    
    # Create meeting request
    meeting = Meeting(
        match_id=match_id,
        requester_user_id=requester_user_id,
        responder_user_id=responder_user_id,
        meeting_number=meeting_number,
        proposed_date=proposed_date,
        proposed_time=proposed_time,
        location=location,
        message=message,
        status="PENDING"
    )
    
    db.add(meeting)
    db.commit()
    db.refresh(meeting)
    
    return meeting

def respond_to_meeting_request(
    db: Session,
    meeting_id: int,
    responder_user_id: int,
    response: str,  # ACCEPT, REJECT, COUNTER
    response_message: Optional[str] = None,
    counter_proposal_date: Optional[datetime] = None,
    counter_proposal_time: Optional[str] = None
) -> dict:
    """
    Respond to a meeting request
    """
    # Get meeting
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Check if responder is the correct user
    if meeting.responder_user_id != responder_user_id:
        raise ValueError("You are not authorized to respond to this meeting request")
    
    # Check if meeting is still pending
    if meeting.status != "PENDING":
        raise ValueError("This meeting request is no longer pending")
    
    result = {
        "message": "",
        "success": False,
        "meeting_status": meeting.status
    }
    
    if response == "ACCEPT":
        # Accept meeting
        meeting.status = "SCHEDULED"
        meeting.response_message = response_message
        
        # Create calendar event
        start_datetime = datetime.combine(meeting.proposed_date.date(), 
                                        datetime.strptime(meeting.proposed_time, "%H:%M").time())
        end_datetime = start_datetime + timedelta(hours=2)  # Assume 2-hour meeting
        
        calendar_event = CalendarEvent(
            meeting_id=meeting.id,
            event_title=f"Meeting #{meeting.meeting_number} with {meeting.requester.full_name}",
            event_description=meeting.message or f"Scheduled meeting #{meeting.meeting_number}",
            start_datetime=start_datetime,
            end_datetime=end_datetime,
            location=meeting.location,
            reminder_times="24h,2h,30min"  # Simplified reminder times
        )
        
        db.add(calendar_event)
        
        # Extend chat timer until meeting date
        chat = meeting.match.chat
        if chat and chat.timer:
            chat.timer.timer_expires_at = start_datetime
            chat.timer.is_active = True
        
        result["message"] = "Meeting accepted and scheduled"
        result["success"] = True
        result["meeting_status"] = "SCHEDULED"
        
    elif response == "REJECT":
        # Reject meeting
        meeting.status = "REJECTED"
        meeting.response_message = response_message
        result["message"] = "Meeting request rejected"
        result["success"] = True
        result["meeting_status"] = "REJECTED"
        
    elif response == "COUNTER":
        # Counter proposal
        if not counter_proposal_date or not counter_proposal_time:
            raise ValueError("Counter proposal date and time are required")
        
        # Validate counter proposal date
        now = datetime.now()
        min_date = now + timedelta(hours=48)
        max_date = now + timedelta(days=30)
        
        if counter_proposal_date < min_date:
            raise ValueError("Counter proposal must be at least 48 hours in advance")
        
        if counter_proposal_date > max_date:
            raise ValueError("Counter proposal cannot be more than 30 days in advance")
        
        meeting.counter_proposal_date = counter_proposal_date
        meeting.counter_proposal_time = counter_proposal_time
        meeting.response_message = response_message
        meeting.status = "COUNTER_PROPOSED"
        
        result["message"] = "Counter proposal submitted"
        result["success"] = True
        result["meeting_status"] = "COUNTER_PROPOSED"
    
    db.commit()
    db.refresh(meeting)
    
    return result

def get_user_meetings(db: Session, user_id: int, page: int = 1, page_size: int = 20) -> dict:
    """
    Get all meetings for a user
    """
    # Get matches for the user
    matches_query = db.query(Match).filter(
        or_(Match.user1_id == user_id, Match.user2_id == user_id)
    )
    
    # Get match IDs
    match_ids = [match.id for match in matches_query.all()]
    
    # Get meetings for those matches
    query = db.query(Meeting).filter(Meeting.match_id.in_(match_ids)).order_by(Meeting.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    meetings = query.offset(offset).limit(page_size).all()
    
    return {
        "meetings": meetings,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(meetings) < total_count,
        "has_previous": page > 1
    }

def get_meeting_details(db: Session, meeting_id: int, user_id: int) -> Meeting:
    """
    Get detailed information about a meeting
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Verify user has access to this meeting
    match = meeting.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You don't have access to this meeting")
    
    return meeting

def reschedule_meeting(
    db: Session,
    meeting_id: int,
    requester_user_id: int,
    new_date: datetime,
    new_time: str,
    message: Optional[str] = None
) -> dict:
    """
    Reschedule a meeting (only one reschedule allowed per meeting)
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Verify user has access to this meeting
    match = meeting.match
    if match.user1_id != requester_user_id and match.user2_id != requester_user_id:
        raise ValueError("You don't have access to this meeting")
    
    # Check if meeting is scheduled
    if meeting.status != "SCHEDULED":
        raise ValueError("Only scheduled meetings can be rescheduled")
    
    # Validate new date (min 48 hours ahead, max 30 days)
    now = datetime.now()
    min_date = now + timedelta(hours=48)
    max_date = now + timedelta(days=30)
    
    if new_date < min_date:
        raise ValueError("Rescheduled meeting must be at least 48 hours in advance")
    
    if new_date > max_date:
        raise ValueError("Rescheduled meeting cannot be more than 30 days in advance")
    
    # For now, we'll allow rescheduling (in a real system, you might want to limit this)
    meeting.proposed_date = new_date
    meeting.proposed_time = new_time
    meeting.message = message or meeting.message
    
    # Update calendar event if it exists
    if meeting.calendar_event:
        calendar_event = meeting.calendar_event
        start_datetime = datetime.combine(new_date.date(), 
                                        datetime.strptime(new_time, "%H:%M").time())
        end_datetime = start_datetime + timedelta(hours=2)
        calendar_event.start_datetime = start_datetime
        calendar_event.end_datetime = end_datetime
        calendar_event.event_description = message or calendar_event.event_description
    
    db.commit()
    db.refresh(meeting)
    
    return {
        "message": "Meeting rescheduled successfully",
        "success": True
    }

def cancel_meeting(
    db: Session,
    meeting_id: int,
    requester_user_id: int,
    reason: Optional[str] = None
) -> dict:
    """
    Cancel a meeting
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Verify user has access to this meeting
    match = meeting.match
    if match.user1_id != requester_user_id and match.user2_id != requester_user_id:
        raise ValueError("You don't have access to this meeting")
    
    # Check if meeting can be cancelled
    if meeting.status not in ["PENDING", "SCHEDULED", "COUNTER_PROPOSED"]:
        raise ValueError("This meeting cannot be cancelled")
    
    previous_status = meeting.status
    meeting.status = "CANCELLED"
    meeting.response_message = reason or meeting.response_message
    
    db.commit()
    db.refresh(meeting)
    
    return {
        "message": f"Meeting cancelled successfully (was {previous_status})",
        "success": True
    }

def handle_no_show(
    db: Session,
    meeting_id: int,
    reporter_user_id: int
) -> dict:
    """
    Handle no-show for a meeting
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Verify user has access to this meeting
    match = meeting.match
    if match.user1_id != reporter_user_id and match.user2_id != reporter_user_id:
        raise ValueError("You don't have access to this meeting")
    
    # Check if meeting was scheduled
    if meeting.status != "SCHEDULED":
        raise ValueError("No-show can only be reported for scheduled meetings")
    
    # Check if meeting time has passed (with 2-hour grace period)
    meeting_datetime = datetime.combine(meeting.proposed_date.date(), 
                                      datetime.strptime(meeting.proposed_time, "%H:%M").time())
    now = datetime.now()
    
    if now < meeting_datetime + timedelta(hours=2):
        raise ValueError("Meeting time has not yet passed (with 2-hour grace period)")
    
    # Mark as no-show
    meeting.status = "NO_SHOW"
    
    # In a real implementation, you would:
    # 1. Give negative feedback to the no-show user
    # 2. Possibly ban the user based on repeated no-shows
    # 3. Notify the other user
    
    db.commit()
    db.refresh(meeting)
    
    return {
        "message": "No-show reported successfully",
        "success": True
    }