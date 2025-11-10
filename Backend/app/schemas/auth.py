from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from app.models.user import GenderEnum

class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$')  # E.164 format
    password: str = Field(..., min_length=8)
    gender: GenderEnum
    date_of_birth: datetime
    
    @validator('password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        if not any(not c.isalnum() for c in v):
            raise ValueError('Password must contain at least one special character')
        return v

class UserRegisterResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    gender: GenderEnum
    date_of_birth: datetime
    is_email_verified: bool
    is_phone_verified: bool
    status: str
    created_at: datetime

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class EmailOTPRequest(BaseModel):
    email: EmailStr

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)
    new_password: str = Field(..., min_length=8)
    
    @validator('new_password')
    def validate_password(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        if not any(not c.isalnum() for c in v):
            raise ValueError('Password must contain at least one special character')
        return v

class OTPRequest(BaseModel):
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$')

class OTPVerifyRequest(BaseModel):
    phone: str = Field(..., pattern=r'^\+?[1-9]\d{1,14}$')
    otp: str = Field(..., min_length=6, max_length=6)

class EmailVerifyRequest(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=6, max_length=6)

class GenericResponse(BaseModel):
    message: str
    success: bool