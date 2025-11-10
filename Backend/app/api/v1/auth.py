from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from app.database import get_db
from app.schemas.auth import UserRegisterRequest, UserRegisterResponse, LoginRequest, TokenResponse, OTPRequest, OTPVerifyRequest, EmailVerifyRequest, GenericResponse, EmailOTPRequest, ForgotPasswordRequest, ResetPasswordRequest
from app.services.auth_service import create_user, get_user_by_email, get_user_by_phone, create_email_otp, create_phone_otp, verify_email_otp, verify_phone_otp, validate_age, verify_password, reset_password

router = APIRouter()

@router.post("/register", response_model=UserRegisterResponse)
def register_user(user_data: UserRegisterRequest, db: Session = Depends(get_db)):
    """
    Register a new user
    """
    # Validate age based on gender
    if not validate_age(user_data.date_of_birth, user_data.gender):
        if user_data.gender.upper() == "MALE":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Male users must be at least 21 years old"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Female users must be at least 18 years old"
            )
    
    # Check if email already exists
    if get_user_by_email(db, user_data.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if phone already exists
    if get_user_by_phone(db, user_data.phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone number already registered"
        )
    
    # Create user
    user = create_user(db, user_data)
    
    # Generate and send email OTP
    email_otp = create_email_otp(db, user.id)
    # In a real application, you would send this via email service
    print(f"Email OTP for {user.email}: {email_otp}")
    
    # Generate and send phone OTP
    phone_otp = create_phone_otp(db, user.id)
    # In a real application, you would send this via SMS service
    print(f"Phone OTP for {user.phone}: {phone_otp}")
    
    # Return response matching UserRegisterResponse schema
    return UserRegisterResponse(
        id=user.id,
        full_name=user.full_name,
        email=user.email,
        phone=user.phone,
        gender=user.gender,
        date_of_birth=user.date_of_birth,
        is_email_verified=user.is_email_verified,
        is_phone_verified=user.is_phone_verified,
        status=user.status,
        created_at=user.created_at
    )

@router.post("/phone-login/request-otp", response_model=GenericResponse)
def request_phone_otp(otp_request: OTPRequest, db: Session = Depends(get_db)):
    """
    Send OTP to user's phone for verification
    """
    user = get_user_by_phone(db, otp_request.phone)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with this phone number"
        )
    
    # Generate and send phone OTP
    phone_otp = create_phone_otp(db, user.id)
    # In a real application, you would send this via SMS service
    print(f"Phone OTP for {user.phone}: {phone_otp}")
    
    return GenericResponse(
        message="OTP sent successfully",
        success=True
    )

@router.post("/phone-login/verify-otp", response_model=GenericResponse)
def verify_phone_otp_endpoint(otp_verify: OTPVerifyRequest, db: Session = Depends(get_db)):
    """
    Verify phone OTP
    """
    user = get_user_by_phone(db, otp_verify.phone)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with this phone number"
        )
    
    if verify_phone_otp(db, user.id, otp_verify.otp):
        return GenericResponse(
            message="Phone verified successfully",
            success=True
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )

@router.post("/verify-email", response_model=GenericResponse)
def verify_email(email_verify: EmailVerifyRequest, db: Session = Depends(get_db)):
    """
    Verify email with OTP
    """
    user = get_user_by_email(db, email_verify.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with this email"
        )
    
    if verify_email_otp(db, user.id, email_verify.otp):
        return GenericResponse(
            message="Email verified successfully",
            success=True
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )

@router.post("/resend-email-otp", response_model=GenericResponse)
def resend_email_otp(otp_request: EmailOTPRequest, db: Session = Depends(get_db)):
    """
    Resend email OTP for verification
    """
    user = get_user_by_email(db, otp_request.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with this email"
        )
    
    # Generate and send new email OTP
    email_otp = create_email_otp(db, user.id)
    # In a real application, you would send this via email service
    print(f"Resent Email OTP for {user.email}: {email_otp}")
    
    return GenericResponse(
        message="OTP sent successfully",
        success=True
    )

@router.post("/forgot-password", response_model=GenericResponse)
def forgot_password(forgot_request: ForgotPasswordRequest, db: Session = Depends(get_db)):
    """
    Send password reset OTP to user's email
    """
    user = get_user_by_email(db, forgot_request.email)
    if not user:
        # We don't reveal if the email exists or not for security reasons
        return GenericResponse(
            message="If the email exists, a password reset OTP has been sent",
            success=True
        )
    
    # Generate and send email OTP for password reset
    email_otp = create_email_otp(db, user.id)
    # In a real application, you would send this via email service
    print(f"Password Reset OTP for {user.email}: {email_otp}")
    
    return GenericResponse(
        message="If the email exists, a password reset OTP has been sent",
        success=True
    )

@router.post("/reset-password", response_model=GenericResponse)
def reset_user_password(reset_request: ResetPasswordRequest, db: Session = Depends(get_db)):
    """
    Reset user password with OTP verification
    """
    user = get_user_by_email(db, reset_request.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found with this email"
        )
    
    # Verify the OTP
    if not verify_email_otp(db, user.id, reset_request.otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP"
        )
    
    # Reset the password
    if not reset_password(db, user.id, reset_request.new_password):
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to reset password"
        )
    
    return GenericResponse(
        message="Password reset successfully",
        success=True
    )

@router.post("/login", response_model=TokenResponse)
def login_user(credentials: LoginRequest, db: Session = Depends(get_db)):
    """
    User login endpoint with JWT token generation
    """
    user = get_user_by_email(db, credentials.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    
    # Check if account is active
    if user.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Account not activated. Please verify email and phone."
        )
    
    # Generate JWT tokens using our utility
    from app.utils.jwt_utils import create_access_token, create_refresh_token
    
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.id, "email": user.email}, expires_delta=access_token_expires
    )
    refresh_token = create_refresh_token(data={"sub": user.id, "email": user.email})
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )