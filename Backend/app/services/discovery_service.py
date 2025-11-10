from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from datetime import datetime, timedelta
from typing import List, Tuple
from app.models.user import User, GenderEnum
from app.models.profile import Profile, Photo
from app.models.discovery import Like, Match, Block, Report, Skip
from app.schemas.discovery import ProfileFilter
import math

def calculate_age(date_of_birth: datetime) -> int:
    """Calculate age from date of birth"""
    today = datetime.today()
    return today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))

def calculate_compatibility_score(current_user: User, target_user: User, db: Session) -> float:
    """
    Calculate compatibility score between two users based on their profiles
    Returns a score between 0.0 and 100.0
    """
    try:
        current_profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
        target_profile = db.query(Profile).filter(Profile.user_id == target_user.id).first()
        
        if not current_profile or not target_profile:
            return 0.0
        
        score = 0.0
        max_score = 100.0
        
        # Age preference matching (20 points)
        if current_profile.min_age_preference and current_profile.max_age_preference:
            target_age = calculate_age(target_user.date_of_birth)
            if current_profile.min_age_preference <= target_age <= current_profile.max_age_preference:
                score += 20.0
        
        # Height preference matching (15 points)
        if current_profile.min_height_preference and current_profile.max_height_preference and target_profile.height:
            if current_profile.min_height_preference <= target_profile.height <= current_profile.max_height_preference:
                score += 15.0
        
        # Education preference matching (15 points)
        if current_profile.education_preference and target_profile.highest_education:
            education_prefs = current_profile.education_preference.split(',')
            if target_profile.highest_education in education_prefs:
                score += 15.0
        
        # Religion preference matching (15 points)
        if current_profile.religion_preference and target_profile.religion:
            religion_prefs = current_profile.religion_preference.split(',')
            if target_profile.religion in religion_prefs:
                score += 15.0
        
        # Location preference matching (10 points)
        if current_profile.location_preference and target_profile.location_preference:
            location_prefs = current_profile.location_preference.split(',')
            if target_profile.location_preference in location_prefs:
                score += 10.0
        
        # Occupation preference matching (10 points)
        if current_profile.occupation_preference and target_profile.occupation:
            occupation_prefs = current_profile.occupation_preference.split(',')
            if target_profile.occupation in occupation_prefs:
                score += 10.0
        
        # Diet preference matching (5 points)
        if current_profile.diet_preference and target_profile.diet_preference:
            if current_profile.diet_preference == target_profile.diet_preference:
                score += 5.0
        
        # Marital status preference matching (5 points)
        if current_profile.marital_status_preference and target_profile.marital_status:
            marital_prefs = current_profile.marital_status_preference.split(',')
            if target_profile.marital_status in marital_prefs:
                score += 5.0
        
        # Ensure score doesn't exceed max
        return min(score, max_score)
    except Exception:
        # Return default score if calculation fails
        return 50.0

def get_discoverable_profiles(
    db: Session, 
    current_user_id: int, 
    page: int = 1, 
    page_size: int = 20,
    filters: ProfileFilter = None
) -> Tuple[List[dict], int]:
    """
    Get profiles that are discoverable for the current user
    Returns tuple of (profiles, total_count)
    """
    # Get current user
    current_user = db.query(User).filter(User.id == current_user_id).first()
    if not current_user:
        return [], 0
    
    # Base query for active users of opposite gender
    query = db.query(User).filter(
        User.id != current_user_id,  # Exclude self
        User.status == "ACTIVE",     # Only active users
        User.gender != current_user.gender  # Opposite gender only
    )
    
    # Exclude users who have been liked by current user
    liked_user_ids = db.query(Like.liked_user_id).filter(Like.user_id == current_user_id).subquery()
    query = query.filter(~User.id.in_(liked_user_ids))
    
    # Exclude users who have been matched with current user
    matched_user_ids = db.query(Match.user2_id).filter(Match.user1_id == current_user_id).union(
        db.query(Match.user1_id).filter(Match.user2_id == current_user_id)
    ).subquery()
    query = query.filter(~User.id.in_(matched_user_ids))
    
    # Exclude users who have been blocked by current user
    blocked_user_ids = db.query(Block.blocked_user_id).filter(Block.user_id == current_user_id).subquery()
    query = query.filter(~User.id.in_(blocked_user_ids))
    
    # Exclude users who have been reported by current user
    reported_user_ids = db.query(Report.reported_user_id).filter(Report.reporter_user_id == current_user_id).subquery()
    query = query.filter(~User.id.in_(reported_user_ids))
    
    # Exclude users who have skipped current user (and skip hasn't expired)
    skip_expiry = datetime.now() - timedelta(days=30)
    skipped_by_user_ids = db.query(Skip.user_id).filter(
        Skip.skipped_user_id == current_user_id,
        Skip.created_at > skip_expiry
    ).subquery()
    query = query.filter(~User.id.in_(skipped_by_user_ids))
    
    # Apply additional filters if provided
    if filters:
        # Join with profiles table for profile-based filters
        query = query.join(Profile, Profile.user_id == User.id)
        
        # Age filter
        if filters.min_age or filters.max_age:
            # Calculate age in query
            today = datetime.today()
            age_expr = func.timestampdiff(
                func.year, 
                User.date_of_birth, 
                func.current_date()
            )
            
            if filters.min_age:
                query = query.filter(age_expr >= filters.min_age)
            if filters.max_age:
                query = query.filter(age_expr <= filters.max_age)
        
        # Height filter
        if filters.min_height:
            query = query.filter(Profile.height >= filters.min_height)
        if filters.max_height:
            query = query.filter(Profile.height <= filters.max_height)
        
        # Education filter
        if filters.education_level:
            query = query.filter(Profile.highest_education == filters.education_level)
        
        # Income filter
        if filters.min_income:
            query = query.filter(Profile.annual_income >= filters.min_income)
        if filters.max_income:
            query = query.filter(Profile.annual_income <= filters.max_income)
        
        # Religion filter
        if filters.religion:
            query = query.filter(Profile.religion == filters.religion)
        
        # Caste filter
        if filters.caste:
            query = query.filter(Profile.caste == filters.caste)
        
        # Location filters (assuming we add city/state to profile)
        # For now, we'll skip these as they're not in the current schema
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    users = query.offset(offset).limit(page_size).all()
    
    # Convert to response format
    profiles = []
    for user in users:
        profile = db.query(Profile).filter(Profile.user_id == user.id).first()
        primary_photo = db.query(Photo).filter(
            Photo.user_id == user.id, 
            Photo.is_primary == True
        ).first()
        
        # Calculate age
        age = calculate_age(user.date_of_birth)
        
        # Calculate compatibility score
        compatibility_score = calculate_compatibility_score(current_user, user, db)
        
        profile_data = {
            "id": profile.id if profile else None,
            "user_id": user.id,
            "full_name": user.full_name,
            "age": age,
            "city": None,  # Not in current schema
            "state": None,  # Not in current schema
            "education": profile.highest_education if profile else None,
            "occupation": profile.occupation if profile else None,
            "religion": profile.religion if profile else None,
            "caste": profile.caste if profile else None,
            "height": profile.height if profile else None,
            "compatibility_score": compatibility_score,
            "is_verified": True,  # Placeholder - implement actual verification logic
            "is_online": False,   # Placeholder - implement actual online status
            "primary_photo_url": primary_photo.photo_url if primary_photo else None,
            "created_at": user.created_at
        }
        profiles.append(profile_data)
    
    return profiles, total_count

def like_profile(db: Session, current_user_id: int, liked_user_id: int) -> dict:
    """
    Like a profile and check for match
    Returns dict with success status and match information
    """
    # Check if user is trying to like themselves
    if current_user_id == liked_user_id:
        raise ValueError("Cannot like your own profile")
    
    # Check if already liked
    existing_like = db.query(Like).filter(
        Like.user_id == current_user_id,
        Like.liked_user_id == liked_user_id
    ).first()
    
    if existing_like:
        raise ValueError("Profile already liked")
    
    # Check if target user exists and is active
    target_user = db.query(User).filter(
        User.id == liked_user_id,
        User.status == "ACTIVE"
    ).first()
    
    if not target_user:
        raise ValueError("User not found or inactive")
    
    # Create like
    like = Like(
        user_id=current_user_id,
        liked_user_id=liked_user_id
    )
    db.add(like)
    
    # Check if there's a mutual like (match)
    is_match = False
    mutual_like = db.query(Like).filter(
        Like.user_id == liked_user_id,
        Like.liked_user_id == current_user_id
    ).first()
    
    if mutual_like:
        # Create match
        match = Match(
            user1_id=min(current_user_id, liked_user_id),
            user2_id=max(current_user_id, liked_user_id)
        )
        db.add(match)
        is_match = True
    
    db.commit()
    
    return {
        "success": True,
        "is_match": is_match,
        "message": "Profile liked successfully" + (" and matched!" if is_match else "")
    }

def skip_profile(db: Session, current_user_id: int, skipped_user_id: int) -> dict:
    """
    Skip a profile (hide for 30 days)
    """
    # Check if user is trying to skip themselves
    if current_user_id == skipped_user_id:
        raise ValueError("Cannot skip your own profile")
    
    # Check if target user exists and is active
    target_user = db.query(User).filter(
        User.id == skipped_user_id,
        User.status == "ACTIVE"
    ).first()
    
    if not target_user:
        raise ValueError("User not found or inactive")
    
    # Create skip with 30-day expiry
    expires_at = datetime.now() + timedelta(days=30)
    
    skip = Skip(
        user_id=current_user_id,
        skipped_user_id=skipped_user_id,
        expires_at=expires_at
    )
    db.add(skip)
    db.commit()
    
    return {
        "success": True,
        "message": "Profile skipped successfully"
    }

def block_user(db: Session, current_user_id: int, blocked_user_id: int, reason: str = None) -> dict:
    """
    Block a user
    """
    # Check if user is trying to block themselves
    if current_user_id == blocked_user_id:
        raise ValueError("Cannot block yourself")
    
    # Check if already blocked
    existing_block = db.query(Block).filter(
        Block.user_id == current_user_id,
        Block.blocked_user_id == blocked_user_id
    ).first()
    
    if existing_block:
        raise ValueError("User already blocked")
    
    # Check if target user exists
    target_user = db.query(User).filter(User.id == blocked_user_id).first()
    if not target_user:
        raise ValueError("User not found")
    
    # Create block
    block = Block(
        user_id=current_user_id,
        blocked_user_id=blocked_user_id,
        reason=reason
    )
    db.add(block)
    db.commit()
    
    return {
        "success": True,
        "message": "User blocked successfully"
    }

def report_user(db: Session, current_user_id: int, reported_user_id: int, reason: str, details: str = None) -> dict:
    """
    Report a user
    """
    # Check if user is trying to report themselves
    if current_user_id == reported_user_id:
        raise ValueError("Cannot report yourself")
    
    # Check if already reported
    existing_report = db.query(Report).filter(
        Report.reporter_user_id == current_user_id,
        Report.reported_user_id == reported_user_id,
        Report.status == "PENDING"
    ).first()
    
    if existing_report:
        raise ValueError("User already reported")
    
    # Check if target user exists
    target_user = db.query(User).filter(User.id == reported_user_id).first()
    if not target_user:
        raise ValueError("User not found")
    
    # Validate reason (should be from predefined list)
    valid_reasons = ["Inappropriate", "Spam", "Fake", "Harassment", "Other"]
    if reason not in valid_reasons:
        raise ValueError(f"Invalid reason. Valid reasons: {', '.join(valid_reasons)}")
    
    # Create report
    report = Report(
        reporter_user_id=current_user_id,
        reported_user_id=reported_user_id,
        reason=reason,
        details=details
    )
    db.add(report)
    db.commit()
    
    return {
        "success": True,
        "message": "User reported successfully"
    }