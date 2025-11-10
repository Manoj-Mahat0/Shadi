from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timedelta
import re
from app.models.discovery import (
    FamilyInquiry, InquiryRevision, Match, Meeting
)
from app.models.user import User

def detect_prohibited_content(text: str) -> List[str]:
    """
    Detect prohibited content in family inquiry text
    """
    violations = []
    
    # Check for dowry-related keywords
    dowry_keywords = [
        'dowry', 'dahej', 'daha', 'dowrie', 'dower', 
        'bride price', 'brideprice', 'dowry demand'
    ]
    
    text_lower = text.lower()
    for keyword in dowry_keywords:
        if keyword in text_lower:
            violations.append(f"Dowry keyword detected: {keyword}")
    
    # Check for discriminatory language
    discriminatory_keywords = [
        'caste', 'religion', 'community', 'race', 'color',
        'lower caste', 'upper caste', 'high caste', 'low caste'
    ]
    
    for keyword in discriminatory_keywords:
        if keyword in text_lower:
            violations.append(f"Discriminatory language detected: {keyword}")
    
    return violations

def create_family_inquiry(
    db: Session,
    initiator_user_id: int,
    match_id: int,
    family_background: str,
    financial_expectations: str,
    living_arrangements: str,
    career_plans: str,
    children_planning: str,
    religious_practices: str,
    special_requirements: Optional[str] = None
) -> FamilyInquiry:
    """
    Create a family inquiry form
    """
    # Validate that all mandatory fields are filled
    if not all([family_background, financial_expectations, living_arrangements,
                career_plans, children_planning, religious_practices]):
        raise ValueError("All mandatory fields must be filled")
    
    # Check for prohibited content
    all_text = f"{family_background} {financial_expectations} {living_arrangements} {career_plans} {children_planning} {religious_practices} {special_requirements or ''}"
    violations = detect_prohibited_content(all_text)
    
    if violations:
        # Log violations (in a real implementation, you might want to flag for admin review)
        print(f"Prohibited content detected: {violations}")
        # For now, we'll allow the inquiry to be created but log the violations
    
    # Check if match exists and user is part of it
    match = db.query(Match).filter(Match.id == match_id).first()
    if not match:
        raise ValueError("Match not found")
    
    if match.user1_id != initiator_user_id and match.user2_id != initiator_user_id:
        raise ValueError("You are not part of this match")
    
    # Check if Meeting 2 was completed successfully
    meeting2 = db.query(Meeting).filter(
        and_(
            Meeting.match_id == match_id,
            Meeting.meeting_number == 2,
            Meeting.status == "READY_FOR_FAMILY_MEETING"
        )
    ).first()
    
    if not meeting2:
        raise ValueError("Meeting 2 must be successfully completed before creating family inquiry")
    
    # Create family inquiry
    inquiry = FamilyInquiry(
        match_id=match_id,
        initiator_user_id=initiator_user_id,
        family_background=family_background,
        financial_expectations=financial_expectations,
        living_arrangements=living_arrangements,
        career_plans=career_plans,
        children_planning=children_planning,
        religious_practices=religious_practices,
        special_requirements=special_requirements
    )
    
    db.add(inquiry)
    db.commit()
    db.refresh(inquiry)
    
    return inquiry

def update_family_inquiry(
    db: Session,
    inquiry_id: int,
    updater_user_id: int,
    family_background: Optional[str] = None,
    financial_expectations: Optional[str] = None,
    living_arrangements: Optional[str] = None,
    career_plans: Optional[str] = None,
    children_planning: Optional[str] = None,
    religious_practices: Optional[str] = None,
    special_requirements: Optional[str] = None
) -> FamilyInquiry:
    """
    Update a family inquiry form
    """
    # Get the inquiry
    inquiry = db.query(FamilyInquiry).filter(FamilyInquiry.id == inquiry_id).first()
    if not inquiry:
        raise ValueError("Family inquiry not found")
    
    # Check if user is part of the match
    match = inquiry.match
    if match.user1_id != updater_user_id and match.user2_id != updater_user_id:
        raise ValueError("You are not part of this match")
    
    # Check if inquiry is in a state that allows updates
    if inquiry.status not in ["PENDING", "NEEDS_CHANGES"]:
        raise ValueError("Inquiry cannot be updated in its current state")
    
    # Update fields if provided
    if family_background is not None:
        inquiry.family_background = family_background
    if financial_expectations is not None:
        inquiry.financial_expectations = financial_expectations
    if living_arrangements is not None:
        inquiry.living_arrangements = living_arrangements
    if career_plans is not None:
        inquiry.career_plans = career_plans
    if children_planning is not None:
        inquiry.children_planning = children_planning
    if religious_practices is not None:
        inquiry.religious_practices = religious_practices
    if special_requirements is not None:
        inquiry.special_requirements = special_requirements
    
    # Check for prohibited content in updated text
    all_text = f"{inquiry.family_background} {inquiry.financial_expectations} {inquiry.living_arrangements} {inquiry.career_plans} {inquiry.children_planning} {inquiry.religious_practices} {inquiry.special_requirements or ''}"
    violations = detect_prohibited_content(all_text)
    
    if violations:
        # Log violations
        print(f"Prohibited content detected in update: {violations}")
    
    inquiry.updated_at = datetime.now()
    db.commit()
    db.refresh(inquiry)
    
    return inquiry

def suggest_changes_to_inquiry(
    db: Session,
    inquiry_id: int,
    reviser_user_id: int,
    changes_suggested: str,
    comments: Optional[str] = None
) -> InquiryRevision:
    """
    Suggest changes to a family inquiry
    """
    # Get the inquiry
    inquiry = db.query(FamilyInquiry).filter(FamilyInquiry.id == inquiry_id).first()
    if not inquiry:
        raise ValueError("Family inquiry not found")
    
    # Check if user is part of the match
    match = inquiry.match
    if match.user1_id != reviser_user_id and match.user2_id != reviser_user_id:
        raise ValueError("You are not part of this match")
    
    # Check if inquiry is in a state that allows changes
    if inquiry.status not in ["PENDING", "NEEDS_CHANGES"]:
        raise ValueError("Inquiry cannot be revised in its current state")
    
    # Check revision count (max 5 rounds)
    if inquiry.revision_count >= 5:
        raise ValueError("Maximum revision rounds (5) reached. Suggest counselor mediation.")
    
    # Create revision
    revision = InquiryRevision(
        family_inquiry_id=inquiry_id,
        reviser_user_id=reviser_user_id,
        changes_suggested=changes_suggested,
        comments=comments,
        revision_number=inquiry.revision_count + 1
    )
    
    # Update inquiry status and revision count
    inquiry.status = "NEEDS_CHANGES"
    inquiry.revision_count += 1
    
    db.add(revision)
    db.commit()
    db.refresh(revision)
    db.refresh(inquiry)
    
    return revision

def approve_family_inquiry(
    db: Session,
    inquiry_id: int,
    approver_user_id: int
) -> dict:
    """
    Approve a family inquiry
    """
    # Get the inquiry
    inquiry = db.query(FamilyInquiry).filter(FamilyInquiry.id == inquiry_id).first()
    if not inquiry:
        raise ValueError("Family inquiry not found")
    
    # Check if user is part of the match
    match = inquiry.match
    if match.user1_id != approver_user_id and match.user2_id != approver_user_id:
        raise ValueError("You are not part of this match")
    
    # Check if inquiry is in a state that allows approval
    if inquiry.status not in ["PENDING", "NEEDS_CHANGES"]:
        raise ValueError("Inquiry cannot be approved in its current state")
    
    # For now, we'll assume both users have approved (in a real implementation,
    # you would track individual approvals)
    inquiry.status = "APPROVED"
    
    db.commit()
    db.refresh(inquiry)
    
    return {
        "message": "Family inquiry approved",
        "success": True,
        "meeting_3_unlocked": True
    }

def get_family_inquiry(
    db: Session,
    inquiry_id: int,
    user_id: int
) -> FamilyInquiry:
    """
    Get a family inquiry (only accessible to match participants)
    """
    inquiry = db.query(FamilyInquiry).filter(FamilyInquiry.id == inquiry_id).first()
    if not inquiry:
        raise ValueError("Family inquiry not found")
    
    # Check if user is part of the match
    match = inquiry.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You don't have access to this family inquiry")
    
    return inquiry

def check_subscription_status(
    db: Session,
    user_id: int
) -> bool:
    """
    Check if user has an active Premium/Elite subscription
    """
    # In a real implementation, you would check the subscriptions table
    # For now, we'll return True to allow testing
    from app.models.discovery import Subscription
    subscription = db.query(Subscription).filter(
        and_(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.end_date > datetime.now()
        )
    ).first()
    
    return subscription is not None

def get_inquiry_revisions(
    db: Session,
    inquiry_id: int,
    user_id: int
) -> List[InquiryRevision]:
    """
    Get all revisions for a family inquiry
    """
    inquiry = db.query(FamilyInquiry).filter(FamilyInquiry.id == inquiry_id).first()
    if not inquiry:
        raise ValueError("Family inquiry not found")
    
    # Check if user is part of the match
    match = inquiry.match
    if match.user1_id != user_id and match.user2_id != user_id:
        raise ValueError("You don't have access to this family inquiry")
    
    return db.query(InquiryRevision).filter(
        InquiryRevision.family_inquiry_id == inquiry_id
    ).order_by(InquiryRevision.created_at.desc()).all()