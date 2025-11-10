from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class PersonalInfo(BaseModel):
    height: Optional[int] = Field(None, gt=0, description="Height in cm")
    weight: Optional[int] = Field(None, gt=0, description="Weight in kg")
    complexion: Optional[str] = Field(None, max_length=50)
    body_type: Optional[str] = Field(None, max_length=50)
    marital_status: Optional[str] = Field(None, max_length=50)
    disabilities: Optional[str] = Field(None, max_length=500)

class EducationCareer(BaseModel):
    highest_education: Optional[str] = Field(None, max_length=100)
    college_name: Optional[str] = Field(None, max_length=200)
    occupation: Optional[str] = Field(None, max_length=100)
    company: Optional[str] = Field(None, max_length=200)
    annual_income: Optional[float] = Field(None, gt=0)
    employed_in: Optional[str] = Field(None, max_length=50)  # Private/Govt/Business

class FamilyDetails(BaseModel):
    father_name: Optional[str] = Field(None, max_length=100)
    father_occupation: Optional[str] = Field(None, max_length=100)
    mother_name: Optional[str] = Field(None, max_length=100)
    mother_occupation: Optional[str] = Field(None, max_length=100)
    siblings: Optional[str] = Field(None, max_length=500)
    family_type: Optional[str] = Field(None, max_length=50)  # Nuclear/Joint/Extended
    family_values: Optional[str] = Field(None, max_length=50)  # Traditional/Orthodox/Modern
    family_status: Optional[str] = Field(None, max_length=50)  # Middle Class/Upper Middle Class/Rich

class ReligiousCulturalInfo(BaseModel):
    religion: Optional[str] = Field(None, max_length=100)
    caste: Optional[str] = Field(None, max_length=100)
    sub_caste: Optional[str] = Field(None, max_length=100)
    gotra: Optional[str] = Field(None, max_length=100)
    manglik_status: Optional[str] = Field(None, max_length=50)  # Yes/No/Partial
    mother_tongue: Optional[str] = Field(None, max_length=100)

class PartnerPreferences(BaseModel):
    min_age_preference: Optional[int] = Field(None, gt=0)
    max_age_preference: Optional[int] = Field(None, gt=0)
    min_height_preference: Optional[int] = Field(None, gt=0)
    max_height_preference: Optional[int] = Field(None, gt=0)
    education_preference: Optional[List[str]] = None
    occupation_preference: Optional[List[str]] = None
    location_preference: Optional[List[str]] = None
    religion_preference: Optional[List[str]] = None
    diet_preference: Optional[str] = Field(None, max_length=50)  # Vegetarian/Non-Vegetarian/Eggetarian
    marital_status_preference: Optional[List[str]] = None

class AboutMe(BaseModel):
    about_me: Optional[str] = Field(None, max_length=1000)


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    
    # Personal Information
    height: Optional[int]
    weight: Optional[int]
    complexion: Optional[str]
    body_type: Optional[str]
    marital_status: Optional[str]
    disabilities: Optional[str]
    
    # Education & Career
    highest_education: Optional[str]
    college_name: Optional[str]
    occupation: Optional[str]
    company: Optional[str]
    annual_income: Optional[float]
    employed_in: Optional[str]
    
    # Family Details
    father_name: Optional[str]
    father_occupation: Optional[str]
    mother_name: Optional[str]
    mother_occupation: Optional[str]
    siblings: Optional[str]
    family_type: Optional[str]
    family_values: Optional[str]
    family_status: Optional[str]
    
    # Religious & Cultural Info
    religion: Optional[str]
    caste: Optional[str]
    sub_caste: Optional[str]
    gotra: Optional[str]
    manglik_status: Optional[str]
    mother_tongue: Optional[str]
    
    # About Me
    about_me: Optional[str]
    
    # Partner Preferences
    min_age_preference: Optional[int]
    max_age_preference: Optional[int]
    min_height_preference: Optional[int]
    max_height_preference: Optional[int]
    education_preference: Optional[List[str]]
    occupation_preference: Optional[List[str]]
    location_preference: Optional[List[str]]
    religion_preference: Optional[List[str]]
    diet_preference: Optional[str]
    marital_status_preference: Optional[List[str]]
    
    # Completion percentage
    completion_percentage: int
    
    # Timestamps
    created_at: datetime
    updated_at: datetime

class PhotoUpload(BaseModel):
    photo_url: str = Field(..., max_length=500)
    is_primary: bool = False
    file_size: Optional[int] = Field(None, description="Size of the file in bytes")
    file_format: Optional[str] = Field(None, max_length=10, description="Format of the file (e.g., JPG, PNG)")

class PhotoResponse(BaseModel):
    id: int
    user_id: int
    photo_url: str
    is_primary: bool
    thumbnail_url: Optional[str]
    file_size: Optional[int]
    file_format: Optional[str]
    created_at: datetime
    updated_at: datetime

class PhotoDeleteResponse(BaseModel):
    message: str
    success: bool

class CompletionResponse(BaseModel):
    completion_percentage: int
    is_complete: bool
    message: str