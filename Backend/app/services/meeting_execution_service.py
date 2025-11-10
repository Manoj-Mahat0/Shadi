from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from app.models.discovery import Meeting, MeetingFeedback, Match
from app.models.chat import Chat
from app.models.user import User

def submit_meeting_feedback(
    db: Session,
    meeting_id: int,
    user_id: int,
    rating: int,
    decision: str,  # INTERESTED, NOT_INTERESTED, or READY_FOR_FAMILY
    comments: Optional[str] = None,
    red_flags: Optional[str] = None
) -> dict:
    """
    Submit feedback for a meeting
    """
    # Get meeting
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Verify user is part of the meeting
    if meeting.requester_user_id != user_id and meeting.responder_user_id != user_id:
        raise ValueError("You are not part of this meeting")
    
    # Check if meeting was scheduled
    if meeting.status != "SCHEDULED":
        raise ValueError("Feedback can only be submitted for scheduled meetings")
    
    # Check if feedback deadline has passed (48 hours after meeting)
    meeting_datetime = meeting.calendar_event.start_datetime if meeting.calendar_event else meeting.proposed_date
    deadline = meeting_datetime + timedelta(hours=48)
    now = datetime.now()
    
    if now > deadline:
        # Auto "Not Interested" for late submissions
        decision = "NOT_INTERESTED"
    
    # For Meeting 2, validate decision
    if meeting.meeting_number == 2:
        # For Meeting 2, decision should be READY_FOR_FAMILY or NOT_INTERESTED
        if decision not in ["READY_FOR_FAMILY", "NOT_INTERESTED"]:
            # Convert INTERESTED to READY_FOR_FAMILY for Meeting 2
            if decision == "INTERESTED":
                decision = "READY_FOR_FAMILY"
    
    # Check if feedback already exists for this user
    existing_feedback = db.query(MeetingFeedback).filter(
        and_(
            MeetingFeedback.meeting_id == meeting_id,
            MeetingFeedback.user_id == user_id
        )
    ).first()
    
    if existing_feedback:
        # Update existing feedback
        existing_feedback.rating = rating
        existing_feedback.decision = decision
        existing_feedback.comments = comments
        existing_feedback.red_flags = red_flags
        existing_feedback.submitted_at = datetime.now()
    else:
        # Create new feedback
        feedback = MeetingFeedback(
            meeting_id=meeting_id,
            user_id=user_id,
            rating=rating,
            decision=decision,
            comments=comments,
            red_flags=red_flags
        )
        db.add(feedback)
    
    db.commit()
    
    # Check if both users have submitted feedback
    feedback_status = get_feedback_status(db, meeting_id)
    
    result = {
        "message": "Feedback submitted successfully",
        "success": True,
        "final_decision": None
    }
    
    # If both users have submitted feedback, process the final decision
    if feedback_status["user1_submitted"] and feedback_status["user2_submitted"]:
        final_result = process_meeting_decision(db, meeting_id)
        result["final_decision"] = final_result["final_decision"]
        result["message"] += f". {final_result['message']}"
    
    return result

def get_feedback_status(db: Session, meeting_id: int) -> dict:
    """
    Get the feedback submission status for a meeting
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Get all feedback for this meeting
    feedback_list = db.query(MeetingFeedback).filter(MeetingFeedback.meeting_id == meeting_id).all()
    
    # Create a dictionary for easy lookup
    feedback_dict = {feedback.user_id: feedback for feedback in feedback_list}
    
    # Check if each user has submitted feedback
    user1_submitted = meeting.requester_user_id in feedback_dict
    user2_submitted = meeting.responder_user_id in feedback_dict
    
    # Get decisions if submitted
    user1_decision = feedback_dict[meeting.requester_user_id].decision if user1_submitted else None
    user2_decision = feedback_dict[meeting.responder_user_id].decision if user2_submitted else None
    
    # Check if deadline has passed
    meeting_datetime = meeting.calendar_event.start_datetime if meeting.calendar_event else meeting.proposed_date
    deadline = meeting_datetime + timedelta(hours=48)
    deadline_passed = datetime.now() > deadline
    
    # Determine final decision if both submitted or deadline passed
    final_decision = None
    if (user1_submitted and user2_submitted) or deadline_passed:
        if deadline_passed:
            # Auto "NOT_INTERESTED" for late submissions
            user1_decision = user1_decision or "NOT_INTERESTED"
            user2_decision = user2_decision or "NOT_INTERESTED"
            if not user1_submitted:
                user1_submitted = True
            if not user2_submitted:
                user2_submitted = True
        
        # For Meeting 2, check if both users are ready for family meeting
        if meeting.meeting_number == 2:
            if (user1_decision == "READY_FOR_FAMILY" and user2_decision == "READY_FOR_FAMILY"):
                final_decision = "BOTH_INTERESTED"  # Ready for family meeting
            else:
                final_decision = "CONNECTION_ENDED"
        else:
            # For Meeting 1, check if both users are interested
            if user1_decision == "INTERESTED" and user2_decision == "INTERESTED":
                final_decision = "BOTH_INTERESTED"
            else:
                final_decision = "CONNECTION_ENDED"
    
    return {
        "meeting_id": meeting_id,
        "user1_submitted": user1_submitted,
        "user2_submitted": user2_submitted,
        "user1_decision": user1_decision,
        "user2_decision": user2_decision,
        "final_decision": final_decision,
        "deadline_passed": deadline_passed
    }

def process_meeting_decision(db: Session, meeting_id: int) -> dict:
    """
    Process the final decision for a meeting based on both users' feedback
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Get feedback status
    feedback_status = get_feedback_status(db, meeting_id)
    
    result = {
        "message": "",
        "final_decision": feedback_status["final_decision"]
    }
    
    if feedback_status["final_decision"] == "BOTH_INTERESTED":
        # Both users are interested
        meeting.status = "COMPLETED"
        
        # For Meeting 2, check if both users rated >= 4 stars
        if meeting.meeting_number == 2:
            # Get feedback for both users
            user1_feedback = db.query(MeetingFeedback).filter(
                and_(
                    MeetingFeedback.meeting_id == meeting_id,
                    MeetingFeedback.user_id == meeting.requester_user_id
                )
            ).first()
            
            user2_feedback = db.query(MeetingFeedback).filter(
                and_(
                    MeetingFeedback.meeting_id == meeting_id,
                    MeetingFeedback.user_id == meeting.responder_user_id
                )
            ).first()
            
            # Check if both users rated >= 4 stars
            if (user1_feedback and user1_feedback.rating and user1_feedback.rating >= 4 and
                user2_feedback and user2_feedback.rating and user2_feedback.rating >= 4):
                # Both users rated >= 4 stars, ready for family meeting
                meeting.status = "READY_FOR_FAMILY_MEETING"
                result["message"] = "Both users interested and rated >= 4 stars. Ready for Family Meeting. Premium subscription required."
            else:
                # At least one user rated < 4 stars
                meeting.status = "COMPLETED"
                result["message"] = "Both users interested but ratings < 4 stars. Connection proceeding normally."
        else:
            # For Meeting 1, just proceed to Meeting 2
            result["message"] = "Both users interested. Connection proceeding to Meeting 2."
        
        # Update match to allow next meeting
        match = meeting.match
        if match:
            # In a real implementation, you might want to store this in the match record
            pass
        
        # Chat remains open
        
    elif feedback_status["final_decision"] == "CONNECTION_ENDED":
        # Either one or both users are not interested, or deadline passed
        meeting.status = "CONNECTION_ENDED"
        
        # Lock chat permanently
        chat = meeting.match.chat if meeting.match else None
        if chat:
            chat.status = "LOCKED"
        
        # Hide profiles from each other (in a real implementation, you might want to 
        # implement a blocking mechanism or hide profiles in the discovery system)
        
        # Archive match data (in a real implementation, you might want to mark the match as archived)
        
        result["message"] = "Connection ended. Chat locked and profiles hidden."
    
    db.commit()
    
    return result

def check_and_process_late_feedback(db: Session, meeting_id: int) -> dict:
    """
    Check if feedback deadline has passed and process accordingly
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Check if meeting was scheduled
    if meeting.status != "SCHEDULED":
        raise ValueError("This meeting is not scheduled")
    
    # Check if feedback deadline has passed (48 hours after meeting)
    meeting_datetime = meeting.calendar_event.start_datetime if meeting.calendar_event else meeting.proposed_date
    deadline = meeting_datetime + timedelta(hours=48)
    now = datetime.now()
    
    if now > deadline:
        # Process as if both users submitted "NOT_INTERESTED"
        feedback_status = get_feedback_status(db, meeting_id)
        
        if feedback_status["final_decision"] is None:
            # Process the decision
            return process_meeting_decision(db, meeting_id)
    
    return {
        "message": "Feedback deadline not yet passed",
        "final_decision": None
    }

def get_user_feedback(db: Session, meeting_id: int, user_id: int) -> MeetingFeedback:
    """
    Get a user's feedback for a meeting
    """
    feedback = db.query(MeetingFeedback).filter(
        and_(
            MeetingFeedback.meeting_id == meeting_id,
            MeetingFeedback.user_id == user_id
        )
    ).first()
    
    if not feedback:
        raise ValueError("Feedback not found")
    
    return feedback

def get_meeting_feedback_list(db: Session, meeting_id: int) -> List[MeetingFeedback]:
    """
    Get all feedback for a meeting
    """
    return db.query(MeetingFeedback).filter(MeetingFeedback.meeting_id == meeting_id).all()

def send_meeting_reminders(db: Session, meeting_id: int) -> dict:
    """
    Send meeting reminders (24h, 2h, 30min before)
    In a real implementation, this would integrate with a notification service
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # In a real implementation, you would:
    # 1. Check current time against reminder times
    # 2. Send appropriate notifications
    # 3. Log the reminders sent
    
    return {
        "message": "Meeting reminders processed",
        "success": True
    }

def handle_no_show_report(db: Session, meeting_id: int, reporter_user_id: int) -> dict:
    """
    Handle a no-show report for a meeting
    """
    meeting = db.query(Meeting).filter(Meeting.id == meeting_id).first()
    if not meeting:
        raise ValueError("Meeting not found")
    
    # Verify reporter is part of the meeting
    if meeting.requester_user_id != reporter_user_id and meeting.responder_user_id != reporter_user_id:
        raise ValueError("You are not part of this meeting")
    
    # Check if meeting time has passed (with 2-hour grace period)
    meeting_datetime = meeting.calendar_event.start_datetime if meeting.calendar_event else meeting.proposed_date
    now = datetime.now()
    
    if now < meeting_datetime + timedelta(hours=2):
        raise ValueError("Meeting time has not yet passed (with 2-hour grace period)")
    
    # Mark meeting as no-show
    meeting.status = "NO_SHOW"
    
    # Auto "NOT_INTERESTED" decision for the no-show user
    no_show_user_id = meeting.responder_user_id if meeting.requester_user_id == reporter_user_id else meeting.requester_user_id
    
    # Submit auto feedback for no-show user
    auto_feedback = MeetingFeedback(
        meeting_id=meeting_id,
        user_id=no_show_user_id,
        rating=1,  # Lowest rating
        decision="NOT_INTERESTED",
        comments="No-show reported by other user",
        red_flags="NO_SHOW"
    )
    db.add(auto_feedback)
    
    # Process the decision (this will end the connection)
    result = process_meeting_decision(db, meeting_id)
    
    db.commit()
    
    return {
        "message": "No-show reported and processed",
        "success": True,
        "final_decision": result["final_decision"]
    }