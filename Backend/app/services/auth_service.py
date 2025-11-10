import random
import string
from datetime import datetime, timedelta
from typing import Optional
from sqlalchemy.orm import Session
from app.models.user import User, Verification, AuditLog
from app.schemas.auth import UserRegisterRequest
from passlib.context import CryptContext
from app.database import SessionLocal
import jwt
from dotenv import load_dotenv
import os

load_dotenv()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7

def generate_otp(length: int = 6) -> str:
    """Generate a random OTP of specified length"""
    return ''.join(random.choices(string.digits, k=length))

def hash_password(password: str) -> str:
    """Hash a password for storing"""
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash"""
    return pwd_context.verify(plain_password, hashed_password)

def validate_age(date_of_birth: datetime, gender: str) -> bool:
    """Validate age based on gender requirements"""
    today = datetime.today()
    age = today.year - date_of_birth.year - ((today.month, today.day) < (date_of_birth.month, date_of_birth.day))
    
    if gender.upper() == "MALE":
        return age >= 21
    elif gender.upper() == "FEMALE":
        return age >= 18
    return False

def create_user(db: Session, user_data: UserRegisterRequest) -> User:
    """Create a new user account"""
    # Hash the password
    hashed_password = hash_password(user_data.password)
    
    # Create user
    db_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        phone=user_data.phone,
        password_hash=hashed_password,
        gender=user_data.gender,
        date_of_birth=user_data.date_of_birth,
        status="PENDING"
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create verification record
    db_verification = Verification(
        user_id=db_user.id
    )
    
    db.add(db_verification)
    db.commit()
    
    # Create audit log
    audit_log = AuditLog(
        user_id=db_user.id,
        action="REGISTER",
        details=f"User registered with email {user_data.email}"
    )
    
    db.add(audit_log)
    db.commit()
    
    return db_user

def get_user_by_email(db: Session, email: str) -> Optional[User]:
    """Get user by email"""
    return db.query(User).filter(User.email == email).first()

def get_user_by_phone(db: Session, phone: str) -> Optional[User]:
    """Get user by phone"""
    return db.query(User).filter(User.phone == phone).first()

def create_email_otp(db: Session, user_id: int) -> str:
    """Create email OTP for verification"""
    otp = generate_otp()
    expires_at = datetime.now() + timedelta(minutes=5)
    
    # Update or create verification record
    verification = db.query(Verification).filter(Verification.user_id == user_id).first()
    if verification:
        verification.email_otp = otp
        verification.email_expires_at = expires_at
        verification.email_attempts = 0
    else:
        verification = Verification(
            user_id=user_id,
            email_otp=otp,
            email_expires_at=expires_at
        )
        db.add(verification)
    
    db.commit()
    
    # Create audit log
    audit_log = AuditLog(
        user_id=user_id,
        action="EMAIL_OTP_SENT",
        details=f"Email OTP sent"
    )
    db.add(audit_log)
    db.commit()
    
    return otp

def create_phone_otp(db: Session, user_id: int) -> str:
    """Create phone OTP for verification"""
    otp = generate_otp()
    expires_at = datetime.now() + timedelta(minutes=5)
    
    # Update or create verification record
    verification = db.query(Verification).filter(Verification.user_id == user_id).first()
    if verification:
        verification.phone_otp = otp
        verification.phone_expires_at = expires_at
        verification.phone_attempts = 0
    else:
        verification = Verification(
            user_id=user_id,
            phone_otp=otp,
            phone_expires_at=expires_at
        )
        db.add(verification)
    
    db.commit()
    
    # Create audit log
    audit_log = AuditLog(
        user_id=user_id,
        action="PHONE_OTP_SENT",
        details=f"Phone OTP sent"
    )
    db.add(audit_log)
    db.commit()
    
    return otp

def verify_email_otp(db: Session, user_id: int, otp: str) -> bool:
    """Verify email OTP"""
    verification = db.query(Verification).filter(Verification.user_id == user_id).first()
    
    if not verification or not verification.email_otp:
        return False
    
    # Check if OTP is expired
    if datetime.now() > verification.email_expires_at:
        return False
    
    # Check attempts
    if verification.email_attempts >= 3:
        return False
    
    # Verify OTP
    if verification.email_otp != otp:
        verification.email_attempts += 1
        db.commit()
        return False
    
    # Success - mark email as verified
    user = db.query(User).filter(User.id == user_id).first()
    user.is_email_verified = True
    verification.email_otp = None
    verification.email_expires_at = None
    verification.email_attempts = 0
    
    # Create audit log
    audit_log = AuditLog(
        user_id=user_id,
        action="EMAIL_VERIFIED",
        details=f"Email verified successfully"
    )
    db.add(audit_log)
    db.commit()
    
    # Check if both email and phone are verified to activate account
    if user.is_email_verified and user.is_phone_verified:
        user.status = "ACTIVE"
        db.commit()
    
    return True

def verify_phone_otp(db: Session, user_id: int, otp: str) -> bool:
    """Verify phone OTP"""
    verification = db.query(Verification).filter(Verification.user_id == user_id).first()
    
    if not verification or not verification.phone_otp:
        return False
    
    # Check if OTP is expired
    if datetime.now() > verification.phone_expires_at:
        return False
    
    # Check attempts
    if verification.phone_attempts >= 3:
        return False
    
    # Verify OTP
    if verification.phone_otp != otp:
        verification.phone_attempts += 1
        db.commit()
        return False
    
    # Success - mark phone as verified
    user = db.query(User).filter(User.id == user_id).first()
    user.is_phone_verified = True
    verification.phone_otp = None
    verification.phone_expires_at = None
    verification.phone_attempts = 0
    
    # Create audit log
    audit_log = AuditLog(
        user_id=user_id,
        action="PHONE_VERIFIED",
        details=f"Phone verified successfully"
    )
    db.add(audit_log)
    db.commit()
    
    # Check if both email and phone are verified to activate account
    if user.is_email_verified and user.is_phone_verified:
        user.status = "ACTIVE"
        db.commit()
    
    return True

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def create_refresh_token(data: dict):
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def authenticate_user(db: Session, email: str, password: str) -> Optional[User]:
    """Authenticate user with email and password"""
    user = get_user_by_email(db, email)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

def get_current_user_from_token(token: str, db: Session) -> Optional[User]:
    """Get current user from JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: int = payload.get("sub")
        if user_id is None:
            return None
        user = db.query(User).filter(User.id == user_id).first()
        return user
    except jwt.PyJWTError:
        return None

def reset_password(db: Session, user_id: int, new_password: str) -> bool:
    """Reset user password"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    
    # Hash the new password
    user.password_hash = hash_password(new_password)
    
    # Create audit log
    audit_log = AuditLog(
        user_id=user_id,
        action="PASSWORD_RESET",
        details=f"Password reset successfully"
    )
    db.add(audit_log)
    db.commit()
    
    return True
