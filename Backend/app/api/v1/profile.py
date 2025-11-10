from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm.session import Session
from typing import List, Optional
import os
from app.database import get_db
from app.dependencies import get_current_user
from app.services.profile_service import (
    get_profile, upload_photo, get_user_photos, delete_photo, get_profile_completion,
    update_profile_personal_info, update_profile_education_career,
    update_profile_family_details, update_profile_religious_cultural_info,
    update_profile_partner_preferences, update_profile_about_me,
    get_or_create_profile # We will implement this helper in the service layer
)
from app.schemas.profile import (
    ProfileResponse, PhotoUpload, PhotoResponse, PhotoDeleteResponse, CompletionResponse,
    PersonalInfo, EducationCareer, FamilyDetails, ReligiousCulturalInfo, PartnerPreferences, AboutMe
)

router = APIRouter()


@router.post("/photos", response_model=PhotoResponse)
def upload_photos(
    photo_data: PhotoUpload,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Upload photos for user profile
    """
    try:
        # Validate file format
        valid_formats = ["JPEG", "PNG", "JPG"]
        if photo_data.file_format and photo_data.file_format.upper() not in valid_formats:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only JPG/PNG allowed"
            )
        
        # Validate file size (5MB max)
        if photo_data.file_size and photo_data.file_size > 5 * 1024 * 1024:  # 5MB
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Max 5MB allowed"
            )
        
        photo = upload_photo(
            db, current_user.id, photo_data.photo_url, 
            photo_data.is_primary, photo_data.file_size, photo_data.file_format
        )
        return photo
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload photo"
        )

@router.get("/me", response_model=Optional[ProfileResponse])
def get_own_profile(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get own profile. Returns 200 OK with null if profile does not exist.
    """
    try:
        profile = get_profile(db, current_user.id)
        if not profile:
            # Return None (which FastAPI translates to 200 OK with null body)
            return None
        return profile
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve profile"
        )

# New PATCH endpoints for granular updates

@router.patch("/me/personal-info", response_model=ProfileResponse)
def update_personal_info_endpoint(
    personal_info: PersonalInfo,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update personal information section of the profile.
    """
    try:
        profile = update_profile_personal_info(db, current_user.id, personal_info)
        return profile
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update personal info")

@router.patch("/me/education-career", response_model=ProfileResponse)
def update_education_career_endpoint(
    education_career: EducationCareer,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update education and career section of the profile.
    """
    try:
        profile = update_profile_education_career(db, current_user.id, education_career)
        return profile
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update education/career info")

@router.patch("/me/family-details", response_model=ProfileResponse)
def update_family_details_endpoint(
    family_details: FamilyDetails,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update family details section of the profile.
    """
    try:
        profile = update_profile_family_details(db, current_user.id, family_details)
        return profile
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update family details")

@router.patch("/me/religious-cultural-info", response_model=ProfileResponse)
def update_religious_cultural_info_endpoint(
    religious_cultural_info: ReligiousCulturalInfo,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update religious and cultural information section of the profile.
    """
    try:
        profile = update_profile_religious_cultural_info(db, current_user.id, religious_cultural_info)
        return profile
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update religious/cultural info")

@router.patch("/me/partner-preferences", response_model=ProfileResponse)
def update_partner_preferences_endpoint(
    partner_preferences: PartnerPreferences,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update partner preferences section of the profile.
    """
    try:
        profile = update_profile_partner_preferences(db, current_user.id, partner_preferences)
        return profile
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update partner preferences")

@router.patch("/me/about-me", response_model=ProfileResponse)
def update_about_me_endpoint(
    about_me: AboutMe,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Update about me section of the profile.
    """
    try:
        profile = update_profile_about_me(db, current_user.id, about_me)
        return profile
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to update about me section")

@router.delete("/photos/{photo_id}", response_model=PhotoDeleteResponse)
def delete_photo_endpoint(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Delete photo
    """
    try:
        delete_photo(db, photo_id, current_user.id)
        return PhotoDeleteResponse(
            message="Photo deleted successfully",
            success=True
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete photo"
        )

@router.get("/completion", response_model=CompletionResponse)
def get_profile_completion_endpoint(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Get profile completion status
    """
    try:
        completion_data = get_profile_completion(db, current_user.id)
        return CompletionResponse(**completion_data)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get profile completion"
        )