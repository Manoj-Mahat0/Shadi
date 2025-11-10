from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.discovery import (
    Wedding, MuhuratConsultation, CalendarDate, 
    FamilyMeeting, Match, Subscription
)
from app.models.user import User

def check_muhurat_unlock_condition(
    db: Session,
    match_id: int,
    user_id: int
) -> dict:
    """
    Check if muhurat selection is unlocked for a match
    """
    # Check if match exists and user is part of it
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        return {"unlocked": False, "error": "Match not found"}
    
    if match.user1_id != user_id and match.user2_id != user_id:
        return {"unlocked": False, "error": "You are not part of this match"}
    
    # Check if family meeting was successful
    family_meeting = db.query(FamilyMeeting).filter(
        and_(
            FamilyMeeting.match_id == match_id,
            FamilyMeeting.status == "PROCEEDING_TO_ENGAGEMENT"
        )
    ).first()
    
    if not family_meeting:
        return {"unlocked": False, "error": "Family meeting must be successfully completed"}
    
    # Check if user has active Premium/Elite subscription
    subscription = db.query(Subscription).filter(
        and_(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.end_date > datetime.now()
        )
    ).first()
    
    if not subscription:
        return {"unlocked": False, "error": "Premium/Elite subscription required"}
    
    return {"unlocked": True, "match": match, "subscription": subscription}

def get_auspicious_dates(
    db: Session,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    month: Optional[int] = None,
    year: Optional[int] = None
) -> List[CalendarDate]:
    """
    Get auspicious dates from the calendar
    """
    query = db.query(CalendarDate)
    
    # Filter by date range
    if start_date:
        query = query.filter(CalendarDate.date >= start_date)
    
    if end_date:
        query = query.filter(CalendarDate.date <= end_date)
    
    # Filter by month/year
    if month:
        query = query.filter(CalendarDate.date.month == month)
    
    if year:
        query = query.filter(CalendarDate.date.year == year)
    
    # Order by date
    query = query.order_by(CalendarDate.date)
    
    return query.all()

def create_wedding_record(
    db: Session,
    match_id: int,
    user_id: int
) -> Wedding:
    """
    Create a wedding record for a match
    """
    # Check unlock condition
    unlock_result = check_muhurat_unlock_condition(db, match_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Check if wedding record already exists
    existing_wedding = db.query(Wedding).filter(Wedding.match_id == match_id).first()
    if existing_wedding:
        return existing_wedding
    
    # Create wedding record
    wedding = Wedding(
        match_id=match_id
    )
    
    db.add(wedding)
    db.commit()
    db.refresh(wedding)
    
    return wedding

def book_astrologer_consultation(
    db: Session,
    user_id: int,
    wedding_id: int,
    groom_dob: datetime,
    groom_time_of_birth: str,
    groom_place_of_birth: str,
    bride_dob: datetime,
    bride_time_of_birth: str,
    bride_place_of_birth: str,
    questions: Optional[str] = None
) -> MuhuratConsultation:
    """
    Book an astrologer consultation for muhurat selection
    """
    # Get wedding record
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding record not found")
    
    # Check if user is part of the match
    match = wedding.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You are not part of this match")
    
    # Check unlock condition
    unlock_result = check_muhurat_unlock_condition(db, wedding.match_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Check subscription type for cost
    subscription = unlock_result["subscription"]
    cost = 0  # Free for Elite users
    if subscription.plan_type != "ELITE":
        cost = 249900  # ₹2,499 in paise
    
    # Check if consultation already exists
    existing_consultation = db.query(MuhuratConsultation).filter(
        MuhuratConsultation.wedding_id == wedding_id
    ).first()
    
    if existing_consultation:
        # Update existing consultation
        existing_consultation.groom_dob = groom_dob
        existing_consultation.groom_time_of_birth = groom_time_of_birth
        existing_consultation.groom_place_of_birth = groom_place_of_birth
        existing_consultation.bride_dob = bride_dob
        existing_consultation.bride_time_of_birth = bride_time_of_birth
        existing_consultation.bride_place_of_birth = bride_place_of_birth
        existing_consultation.questions = questions
        existing_consultation.cost = cost
        existing_consultation.status = "PENDING"
        consultation = existing_consultation
    else:
        # Create new consultation
        consultation = MuhuratConsultation(
            wedding_id=wedding_id,
            groom_dob=groom_dob,
            groom_time_of_birth=groom_time_of_birth,
            groom_place_of_birth=groom_place_of_birth,
            bride_dob=bride_dob,
            bride_time_of_birth=bride_time_of_birth,
            bride_place_of_birth=bride_place_of_birth,
            questions=questions,
            cost=cost,
            status="PENDING"
        )
        db.add(consultation)
    
    db.commit()
    db.refresh(consultation)
    
    return consultation

def confirm_muhurat_date(
    db: Session,
    user_id: int,
    wedding_id: int,
    muhurat_date: datetime,
    muhurat_location: str
) -> dict:
    """
    Confirm the muhurat date for a wedding
    """
    # Get wedding record
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding record not found")
    
    # Check if user is part of the match
    match = wedding.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You are not part of this match")
    
    # Check unlock condition
    unlock_result = check_muhurat_unlock_condition(db, wedding.match_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Validate date (minimum 60 days from today)
    min_date = datetime.now() + timedelta(days=60)
    if muhurat_date < min_date:
        raise ValueError("Wedding date must be at least 60 days from today")
    
    # Recommended: 6-12 months ahead
    recommended_min = datetime.now() + timedelta(days=180)  # 6 months
    recommended_max = datetime.now() + timedelta(days=365)  # 12 months
    
    if muhurat_date < recommended_min or muhurat_date > recommended_max:
        print("Warning: Date is not within the recommended 6-12 months range")
    
    # Confirm the wedding date
    wedding.muhurat_date = muhurat_date
    wedding.muhurat_location = muhurat_location
    wedding.is_confirmed = True
    wedding.confirmation_date = datetime.now()
    wedding.updated_at = datetime.now()
    
    db.commit()
    db.refresh(wedding)
    
    return {
        "message": "Wedding date confirmed successfully",
        "success": True,
        "wedding_confirmed": True
    }

def change_muhurat_date(
    db: Session,
    user_id: int,
    wedding_id: int,
    new_date: datetime,
    new_location: str,
    reason: Optional[str] = None
) -> dict:
    """
    Change the muhurat date for a wedding
    """
    # Get wedding record
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding record not found")
    
    # Check if wedding is confirmed
    if not wedding.is_confirmed:
        raise ValueError("Wedding date must be confirmed before it can be changed")
    
    # Check if user is part of the match
    match = wedding.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You are not part of this match")
    
    # Check unlock condition
    unlock_result = check_muhurat_unlock_condition(db, wedding.match_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Validate new date (minimum 60 days from today)
    min_date = datetime.now() + timedelta(days=60)
    if new_date < min_date:
        raise ValueError("New wedding date must be at least 60 days from today")
    
    # Calculate days before wedding
    days_before_wedding = (wedding.muhurat_date - datetime.now()).days
    
    # Determine change fee
    change_fee = 0
    if days_before_wedding < 90:
        # Less than 90 days before wedding - charge fee
        change_fee = 500000  # ₹5,000 in paise
        print(f"Change fee of ₹5,000 will be applied as wedding is less than 90 days away")
    
    # Change the wedding date
    old_date = wedding.muhurat_date
    wedding.muhurat_date = new_date
    wedding.muhurat_location = new_location
    wedding.updated_at = datetime.now()
    
    db.commit()
    db.refresh(wedding)
    
    return {
        "message": f"Wedding date changed from {old_date} to {new_date}",
        "success": True,
        "change_fee": change_fee
    }

def get_wedding_details(
    db: Session,
    wedding_id: int,
    user_id: int
) -> Wedding:
    """
    Get wedding details
    """
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding record not found")
    
    # Check if user is part of the match
    match = wedding.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You don't have access to this wedding")
    
    return wedding

def get_astrologer_consultations(
    db: Session,
    wedding_id: int,
    user_id: int
) -> List[MuhuratConsultation]:
    """
    Get all astrologer consultations for a wedding
    """
    # Get wedding record
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding record not found")
    
    # Check if user is part of the match
    match = wedding.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You don't have access to this wedding")
    
    return wedding.consultations