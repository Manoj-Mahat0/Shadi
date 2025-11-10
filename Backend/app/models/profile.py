from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, DECIMAL
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import date
from typing import Optional

class Profile(Base):
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Personal Information
    height = Column(Integer)  # in cm
    weight = Column(Integer)  # in kg
    complexion = Column(String(50))
    body_type = Column(String(50))
    marital_status = Column(String(50))
    disabilities = Column(Text)
    
    # Education & Career
    highest_education = Column(String(100))
    college_name = Column(String(200))
    occupation = Column(String(100))
    company = Column(String(200))
    annual_income = Column(DECIMAL(15, 2))
    employed_in = Column(String(50))  # Private/Govt/Business
    
    # Family Details
    father_name = Column(String(100))
    father_occupation = Column(String(100))
    mother_name = Column(String(100))
    mother_occupation = Column(String(100))
    siblings = Column(Text)
    family_type = Column(String(50))  # Nuclear/Joint/Extended
    family_values = Column(String(50))  # Traditional/Orthodox/Modern
    family_status = Column(String(50))  # Middle Class/Upper Middle Class/Rich
    
    # Religious & Cultural Info
    religion = Column(String(100))
    caste = Column(String(100))
    sub_caste = Column(String(100))
    gotra = Column(String(100))
    manglik_status = Column(String(50))  # Yes/No/Partial
    mother_tongue = Column(String(100))
    
    # About Me
    about_me = Column(Text(1000))  # Max 1000 characters
    
    # Partner Preferences
    min_age_preference = Column(Integer)
    max_age_preference = Column(Integer)
    min_height_preference = Column(Integer)
    max_height_preference = Column(Integer)
    education_preference = Column(Text)
    occupation_preference = Column(Text)
    location_preference = Column(Text)
    religion_preference = Column(Text)
    diet_preference = Column(String(50))  # Vegetarian/Non-Vegetarian/Eggetarian
    marital_status_preference = Column(Text)
    
    # Completion percentage
    completion_percentage = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationship with User
    user = relationship("User", back_populates="profile")

    @property
    def full_name(self) -> Optional[str]:
        return self.user.full_name if self.user else None

    @property
    def age(self) -> Optional[int]:
        if self.user and self.user.date_of_birth:
            today = date.today()
            dob = self.user.date_of_birth.date()
            return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        return None

    @property
    def is_premium(self) -> bool:
        # Assuming user status or subscription status determines premium status
        # For now, return False or check a status field on User if available
        # Assuming 'status' field on User model might indicate premium status if implemented
        # Since we don't have a clear premium flag on User, we default to False
        return False

    @property
    def city(self) -> Optional[str]:
        # Placeholder for location data not currently in Profile model
        return None

    @property
    def state(self) -> Optional[str]:
        # Placeholder for location data not currently in Profile model
        return None

    @property
    def location(self) -> Optional[str]:
        # Placeholder for location data not currently in Profile model
        if self.city and self.state:
            return f"{self.city}, {self.state}"
        return None

class Photo(Base):
    __tablename__ = "photos"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    photo_url = Column(String(500), nullable=False)
    is_primary = Column(Boolean, default=False)
    thumbnail_url = Column(String(500))
    file_size = Column(Integer)  # in bytes
    file_format = Column(String(10))  # JPEG, PNG
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationship with User
    user = relationship("User", back_populates="photos")