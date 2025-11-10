from sqlalchemy.orm import Session
from app.models.profile import Profile, Photo
from app.models.user import User
from app.schemas.profile import (
    PersonalInfo, EducationCareer, FamilyDetails, ReligiousCulturalInfo,
    PartnerPreferences, AboutMe
)
from typing import Optional, List
import os

def calculate_completion_percentage(profile_data: dict) -> int:
    """
    Calculate profile completion percentage based on filled fields
    """
    total_fields = 30  # Approximate number of important fields
    filled_fields = 0
    
    # Personal Information (6 fields)
    personal_fields = ['height', 'weight', 'complexion', 'body_type', 'marital_status', 'disabilities']
    for field in personal_fields:
        if profile_data.get(field):
            filled_fields += 1
    
    # Education & Career (6 fields)
    education_fields = ['highest_education', 'college_name', 'occupation', 'company', 'annual_income', 'employed_in']
    for field in education_fields:
        if profile_data.get(field):
            filled_fields += 1
    
    # Family Details (8 fields)
    family_fields = ['father_name', 'father_occupation', 'mother_name', 'mother_occupation', 
                     'siblings', 'family_type', 'family_values', 'family_status']
    for field in family_fields:
        if profile_data.get(field):
            filled_fields += 1
    
    # Religious & Cultural Info (6 fields)
    religious_fields = ['religion', 'caste', 'sub_caste', 'gotra', 'manglik_status', 'mother_tongue']
    for field in religious_fields:
        if profile_data.get(field):
            filled_fields += 1
    
    # Partner Preferences (10 fields)
    preference_fields = ['min_age_preference', 'max_age_preference', 'min_height_preference', 
                         'max_height_preference', 'education_preference', 'occupation_preference', 
                         'location_preference', 'religion_preference', 'diet_preference', 'marital_status_preference']
    for field in preference_fields:
        if profile_data.get(field):
            filled_fields += 1
    
    # About Me (1 field)
    if profile_data.get('about_me'):
        filled_fields += 1
    
    # Photos (at least 3 required for 80% completion)
    # This will be checked separately
    
    return min(int((filled_fields / total_fields) * 100), 100)

def get_profile(db: Session, user_id: int) -> Optional[Profile]:
    """
    Get profile by user ID
    """
    return db.query(Profile).filter(Profile.user_id == user_id).first()

def get_or_create_profile(db: Session, user_id: int) -> Profile:
    """
    Get profile by user ID, or create a new one if it doesn't exist.
    """
    profile = get_profile(db, user_id)
    if not profile:
        profile = Profile(user_id=user_id)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile

def recalculate_and_update_profile(db: Session, user_id: int) -> Profile:
    """
    Recalculate completion percentage and update user status if complete.
    """
    updated_profile = get_profile(db, user_id)
    if not updated_profile:
        # Should not happen if called after an update, but handle defensively
        return get_or_create_profile(db, user_id)

    profile_dict = {
        'height': updated_profile.height,
        'weight': updated_profile.weight,
        'complexion': updated_profile.complexion,
        'body_type': updated_profile.body_type,
        'marital_status': updated_profile.marital_status,
        'disabilities': updated_profile.disabilities,
        'highest_education': updated_profile.highest_education,
        'college_name': updated_profile.college_name,
        'occupation': updated_profile.occupation,
        'company': updated_profile.company,
        'annual_income': updated_profile.annual_income,
        'employed_in': updated_profile.employed_in,
        'father_name': updated_profile.father_name,
        'father_occupation': updated_profile.father_occupation,
        'mother_name': updated_profile.mother_name,
        'mother_occupation': updated_profile.mother_occupation,
        'siblings': updated_profile.siblings,
        'family_type': updated_profile.family_type,
        'family_values': updated_profile.family_values,
        'family_status': updated_profile.family_status,
        'religion': updated_profile.religion,
        'caste': updated_profile.caste,
        'sub_caste': updated_profile.sub_caste,
        'gotra': updated_profile.gotra,
        'manglik_status': updated_profile.manglik_status,
        'mother_tongue': updated_profile.mother_tongue,
        'about_me': updated_profile.about_me,
        'min_age_preference': updated_profile.min_age_preference,
        'max_age_preference': updated_profile.max_age_preference,
        'min_height_preference': updated_profile.min_height_preference,
        'max_height_preference': updated_profile.max_height_preference,
        'education_preference': updated_profile.education_preference,
        'occupation_preference': updated_profile.occupation_preference,
        'location_preference': updated_profile.location_preference,
        'religion_preference': updated_profile.religion_preference,
        'diet_preference': updated_profile.diet_preference,
        'marital_status_preference': updated_profile.marital_status_preference,
    }
    
    completion_percentage = calculate_completion_percentage(profile_dict)
    updated_profile.completion_percentage = completion_percentage
    
    # Update user status if profile is complete
    if completion_percentage >= 80:
        user = db.query(User).filter(User.id == user_id).first()
        if user:
            user.status = "ACTIVE"
    
    db.commit()
    db.refresh(updated_profile)
    
    return updated_profile

def update_profile_personal_info(db: Session, user_id: int, personal_info: PersonalInfo) -> Profile:
    """
    Update personal information in profile
    """
    profile = get_or_create_profile(db, user_id)
    
    profile.height = personal_info.height
    profile.weight = personal_info.weight
    profile.complexion = personal_info.complexion
    profile.body_type = personal_info.body_type
    profile.marital_status = personal_info.marital_status
    profile.disabilities = personal_info.disabilities
    
    db.commit()
    # Recalculate completion and update user status
    return recalculate_and_update_profile(db, user_id)

def update_profile_education_career(db: Session, user_id: int, education_career: EducationCareer) -> Profile:
    """
    Update education and career information in profile
    """
    profile = get_or_create_profile(db, user_id)
    
    profile.highest_education = education_career.highest_education
    profile.college_name = education_career.college_name
    profile.occupation = education_career.occupation
    profile.company = education_career.company
    profile.annual_income = education_career.annual_income
    profile.employed_in = education_career.employed_in
    
    db.commit()
    # Recalculate completion and update user status
    return recalculate_and_update_profile(db, user_id)

def update_profile_family_details(db: Session, user_id: int, family_details: FamilyDetails) -> Profile:
    """
    Update family details in profile
    """
    profile = get_or_create_profile(db, user_id)
    
    profile.father_name = family_details.father_name
    profile.father_occupation = family_details.father_occupation
    profile.mother_name = family_details.mother_name
    profile.mother_occupation = family_details.mother_occupation
    profile.siblings = family_details.siblings
    profile.family_type = family_details.family_type
    profile.family_values = family_details.family_values
    profile.family_status = family_details.family_status
    
    db.commit()
    # Recalculate completion and update user status
    return recalculate_and_update_profile(db, user_id)

def update_profile_religious_cultural_info(db: Session, user_id: int, religious_cultural_info: ReligiousCulturalInfo) -> Profile:
    """
    Update religious and cultural information in profile
    """
    profile = get_or_create_profile(db, user_id)
    
    profile.religion = religious_cultural_info.religion
    profile.caste = religious_cultural_info.caste
    profile.sub_caste = religious_cultural_info.sub_caste
    profile.gotra = religious_cultural_info.gotra
    profile.manglik_status = religious_cultural_info.manglik_status
    profile.mother_tongue = religious_cultural_info.mother_tongue
    
    db.commit()
    # Recalculate completion and update user status
    return recalculate_and_update_profile(db, user_id)

def update_profile_partner_preferences(db: Session, user_id: int, partner_preferences: PartnerPreferences) -> Profile:
    """
    Update partner preferences in profile
    """
    profile = get_or_create_profile(db, user_id)
    
    profile.min_age_preference = partner_preferences.min_age_preference
    profile.max_age_preference = partner_preferences.max_age_preference
    profile.min_height_preference = partner_preferences.min_height_preference
    profile.max_height_preference = partner_preferences.max_height_preference
    profile.education_preference = ','.join(partner_preferences.education_preference) if partner_preferences.education_preference else None
    profile.occupation_preference = ','.join(partner_preferences.occupation_preference) if partner_preferences.occupation_preference else None
    profile.location_preference = ','.join(partner_preferences.location_preference) if partner_preferences.location_preference else None
    profile.religion_preference = ','.join(partner_preferences.religion_preference) if partner_preferences.religion_preference else None
    profile.diet_preference = partner_preferences.diet_preference
    profile.marital_status_preference = ','.join(partner_preferences.marital_status_preference) if partner_preferences.marital_status_preference else None
    
    db.commit()
    # Recalculate completion and update user status
    return recalculate_and_update_profile(db, user_id)

def update_profile_about_me(db: Session, user_id: int, about_me: AboutMe) -> Profile:
    """
    Update about me section in profile
    """
    profile = get_or_create_profile(db, user_id)
    
    profile.about_me = about_me.about_me
    
    db.commit()
    # Recalculate completion and update user status
    return recalculate_and_update_profile(db, user_id)

def upload_photo(db: Session, user_id: int, photo_url: str, is_primary: bool = False, 
                 file_size: Optional[int] = None, file_format: Optional[str] = None) -> Photo:
    """
    Upload a photo for the user
    """
    # Check if user already has 8 photos
    photo_count = db.query(Photo).filter(Photo.user_id == user_id).count()
    if photo_count >= 8:
        raise ValueError("Maximum 8 photos allowed")
    
    # If this is primary photo, unset primary flag for other photos
    if is_primary:
        db.query(Photo).filter(Photo.user_id == user_id).update({Photo.is_primary: False})
        db.commit()
    
    # Create photo record
    db_photo = Photo(
        user_id=user_id,
        photo_url=photo_url,
        is_primary=is_primary,
        file_size=file_size,
        file_format=file_format
    )
    
    db.add(db_photo)
    db.commit()
    db.refresh(db_photo)
    
    return db_photo

def get_user_photos(db: Session, user_id: int) -> List[Photo]:
    """
    Get all photos for a user
    """
    return db.query(Photo).filter(Photo.user_id == user_id).all()

def delete_photo(db: Session, photo_id: int, user_id: int) -> bool:
    """
    Delete a photo
    """
    photo = db.query(Photo).filter(Photo.id == photo_id, Photo.user_id == user_id).first()
    if not photo:
        raise ValueError("Photo not found")
    
    # If this was the primary photo, set another photo as primary if available
    if photo.is_primary:
        other_photo = db.query(Photo).filter(Photo.user_id == user_id, Photo.id != photo_id).first()
        if other_photo:
            other_photo.is_primary = True
            db.commit()
    
    db.delete(photo)
    db.commit()
    return True

def get_profile_completion(db: Session, user_id: int) -> dict:
    """
    Get profile completion status
    """
    profile = get_profile(db, user_id)
    if not profile:
        return {
            "completion_percentage": 0,
            "is_complete": False,
            "message": "Profile not found"
        }
    
    # Count photos
    photo_count = db.query(Photo).filter(Photo.user_id == user_id).count()
    
    # Check if minimum photos are uploaded
    if photo_count < 3:
        return {
            "completion_percentage": profile.completion_percentage,
            "is_complete": False,
            "message": f"Upload at least 3 photos. Currently uploaded: {photo_count}"
        }
    
    # Check if profile is complete (≥80%)
    is_complete = profile.completion_percentage >= 80
    
    return {
        "completion_percentage": profile.completion_percentage,
        "is_complete": is_complete,
        "message": "Profile complete" if is_complete else "Profile needs more information"
    }