import re
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
import hashlib
import bcrypt
import logging
from app.models.chat import SecurityLog
from app.models.user import AuditLog
from app.models.user import User
from app.models.chat import Message, Chat
from app.models.discovery import Report

# Set up logging
logger = logging.getLogger(__name__)

# Phone number regex patterns
PHONE_PATTERNS = [
    r'\d{10}',  # 10 digits
    r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',  # 3-3-4 format with separators
    r'\+91[-.\s]?\d{10}',  # +91 country code format
]

# Text number patterns
TEXT_NUMBER_PATTERNS = [
    r'\b(zero|one|two|three|four|five|six|seven|eight|nine)\s*(zero|one|two|three|four|five|six|seven|eight|nine)?\s*(zero|one|two|three|four|five|six|seven|eight|nine)?\s*(zero|one|two|three|four|five|six|seven|eight|nine)?\s*(zero|one|two|three|four|five|six|seven|eight|nine)?\b',
    r'\b(double|triple)\s+(zero|one|two|three|four|five|six|seven|eight|nine)\b',
]

# Keyword patterns
KEYWORD_PATTERNS = [
    r'\b(call|calls?|contact|contacts?|phone|phones?|number|numbers?|mobile|cell)\b',
    r'\b(email|emails?|gmail|yahoo|hotmail|outlook)\b',
    r'\b(whatsapp|insta|instagram|facebook|snapchat|twitter|linkedin)\b',
]

# Common password patterns to avoid
COMMON_PASSWORDS = [
    'password', '12345678', 'qwertyui', 'letmein123', 'welcome1',
    'admin123', 'user123', 'pass1234', 'login123', 'abc12345'
]

def validate_phone_numbers(text: str) -> bool:
    """
    Check if text contains phone numbers using regex patterns
    """
    for pattern in PHONE_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def validate_text_numbers(text: str) -> bool:
    """
    Check if text contains spelled-out phone numbers
    """
    for pattern in TEXT_NUMBER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def validate_keywords(text: str) -> bool:
    """
    Check if text contains prohibited keywords
    """
    for pattern in KEYWORD_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def detect_obfuscated_patterns(text: str) -> bool:
    """
    Detect obfuscated patterns (AI learning component)
    """
    # Simple obfuscation detection
    obfuscated_patterns = [
        r'[cck]\s*[a@4]\s*[l1]\s*[l1]',  # call variations
        r'[wvw]{2,}\s*[a@4]\s*[p]\s*[s5]\s*[a@4]',  # whatsapp variations
        r'[c]\s*[o0]\s*[n]\s*[t7]\s*[a@4]\s*[c]\s*[t7]',  # contact variations
    ]
    
    for pattern in obfuscated_patterns:
        if re.search(pattern, text, re.IGNORECASE):
            return True
    return False

def validate_message_content(text: str) -> Tuple[bool, List[str]]:
    """
    Validate message content for prohibited content
    Returns (is_valid, list_of_violations)
    """
    violations = []
    
    # Check for phone numbers
    if validate_phone_numbers(text):
        violations.append("PHONE_NUMBER")
    
    # Check for text numbers
    if validate_text_numbers(text):
        violations.append("TEXT_NUMBER")
    
    # Check for prohibited keywords
    if validate_keywords(text):
        violations.append("PROHIBITED_KEYWORD")
    
    # Check for obfuscated patterns
    if detect_obfuscated_patterns(text):
        violations.append("OBFUSCATED_PATTERN")
    
    # Message is valid if no violations found
    is_valid = len(violations) == 0
    
    return is_valid, violations

def log_security_violation(
    db: Session,
    user_id: int,
    chat_id: int,
    message_content: str,
    violation_type: str,
    violation_details: str,
    action_taken: str
) -> SecurityLog:
    """
    Log a security violation
    """
    security_log = SecurityLog(
        user_id=user_id,
        chat_id=chat_id,
        message_content=message_content,
        violation_type=violation_type,
        violation_details=violation_details,
        action_taken=action_taken
    )
    
    db.add(security_log)
    db.commit()
    db.refresh(security_log)
    
    return security_log

def get_user_violations(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20
) -> dict:
    """
    Get security violations for a user
    """
    query = db.query(SecurityLog).filter(SecurityLog.user_id == user_id)
    
    # Order by creation date (newest first)
    query = query.order_by(SecurityLog.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    violations = query.offset(offset).limit(page_size).all()
    
    return {
        "violations": violations,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(violations) < total_count,
        "has_previous": page > 1
    }

def get_violation_count(
    db: Session,
    user_id: int
) -> int:
    """
    Get total violation count for a user
    """
    return db.query(SecurityLog).filter(SecurityLog.user_id == user_id).count()

def determine_action_for_violation(
    db: Session,
    user_id: int
) -> str:
    """
    Determine appropriate action based on violation count
    """
    violation_count = get_violation_count(db, user_id)
    
    if violation_count == 1:
        return "WARNING"
    elif violation_count == 2:
        return "WARNING_STRICT"
    elif violation_count == 3:
        return "BAN_24H"
    elif violation_count == 5:
        return "BAN_7D"
    elif violation_count >= 10:
        return "BAN_PERMANENT"
    else:
        return "BLOCK_MESSAGE"

def apply_violation_action(
    db: Session,
    user_id: int,
    action: str
) -> dict:
    """
    Apply the determined action for a violation
    """
    result = {
        "action_taken": action,
        "ban_duration_hours": 0,
        "ban_end_time": None
    }
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return result
    
    if action == "BAN_24H":
        # Set user status to suspended for 24 hours
        user.status = "SUSPENDED"
        ban_end_time = datetime.now() + timedelta(hours=24)
        user.updated_at = datetime.now()
        result["ban_duration_hours"] = 24
        result["ban_end_time"] = ban_end_time
        
        # Log the suspension
        audit_log = AuditLog(
            user_id=user_id,
            action="USER_SUSPENDED_24H",
            details="24-hour suspension for security violation"
        )
        db.add(audit_log)
        
    elif action == "BAN_7D":
        # Set user status to suspended for 7 days
        user.status = "SUSPENDED"
        ban_end_time = datetime.now() + timedelta(days=7)
        user.updated_at = datetime.now()
        result["ban_duration_hours"] = 168  # 7 days
        result["ban_end_time"] = ban_end_time
        
        # Log the suspension
        audit_log = AuditLog(
            user_id=user_id,
            action="USER_SUSPENDED_7D",
            details="7-day suspension for repeated security violations"
        )
        db.add(audit_log)
        
    elif action == "BAN_PERMANENT":
        # Set user status to permanently banned
        user.status = "BANNED"
        user.updated_at = datetime.now()
        
        # Log the ban
        audit_log = AuditLog(
            user_id=user_id,
            action="USER_BANNED_PERMANENT",
            details="Permanent ban for excessive security violations"
        )
        db.add(audit_log)
    
    db.commit()
    
    return result

def validate_password_strength(password: str) -> Tuple[bool, List[str]]:
    """
    Validate password strength
    Returns (is_valid, list_of_requirements)
    """
    requirements = []
    
    # Check length
    if len(password) < 8:
        requirements.append("Minimum 8 characters required")
    
    # Check for uppercase letter
    if not re.search(r'[A-Z]', password):
        requirements.append("At least 1 uppercase letter required")
    
    # Check for number
    if not re.search(r'[0-9]', password):
        requirements.append("At least 1 number required")
    
    # Check for special character
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        requirements.append("At least 1 special character required")
    
    # Check for common passwords
    if password.lower() in COMMON_PASSWORDS:
        requirements.append("Password is too common")
    
    # Password is valid if all requirements are met
    is_valid = len(requirements) == 0
    
    return is_valid, requirements

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against its hash
    """
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def check_login_attempts(
    db: Session,
    email: str,
    ip_address: Optional[str] = None
) -> bool:
    """
    Check if user has exceeded login attempts
    """
    # In a real implementation, we would track failed login attempts
    # For now, we'll just check if the user exists
    user = db.query(User).filter(User.email == email).first()
    return user is not None

def log_audit_event(
    db: Session,
    user_id: int,
    action: str,
    details: Optional[str] = None,
    ip_address: Optional[str] = None
) -> AuditLog:
    """
    Log an audit event
    """
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        details=details,
        ip_address=ip_address
    )
    
    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)
    
    return audit_log

def report_fraud(
    db: Session,
    reporter_user_id: int,
    reported_user_id: int,
    reason: str,
    details: str
) -> Report:
    """
    Report fraudulent activity
    """
    # Create a report in the discovery module's Report table
    report = Report(
        reporter_user_id=reporter_user_id,
        reported_user_id=reported_user_id,
        reason=reason,
        details=details,
        status="PENDING"
    )
    
    db.add(report)
    db.commit()
    db.refresh(report)
    
    # Log the fraud report
    audit_log = AuditLog(
        user_id=reporter_user_id,
        action="FRAUD_REPORT_SUBMITTED",
        details=f"Reported user {reported_user_id} for {reason}"
    )
    db.add(audit_log)
    db.commit()
    
    return report

def validate_email(email: str) -> bool:
    """
    Validate email format
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone: str) -> bool:
    """
    Validate Indian mobile number format
    """
    # Indian mobile numbers: 10 digits starting with 6,7,8,9
    pattern = r'^[6-9]\d{9}$'
    return re.match(pattern, phone) is not None

def detect_fake_profile(
    db: Session,
    user_id: int
) -> bool:
    """
    Detect fake profile indicators (simplified implementation)
    """
    # In a real implementation, this would include:
    # - Reverse image search on photos
    # - Check if photos used elsewhere
    # - Detect stock photos
    # - Face matching across profiles
    
    # For now, we'll return False (no fake profile detected)
    return False

def validate_payment_webhook(
    webhook_data: dict,
    webhook_signature: str,
    secret_key: str
) -> bool:
    """
    Validate Razorpay webhook signature
    """
    # In a real implementation, we would verify the webhook signature
    # using the Razorpay SDK or manual signature verification
    
    # For now, we'll just return True (valid)
    return True

def track_payment_attempt(
    db: Session,
    user_id: int,
    payment_id: str,
    success: bool,
    ip_address: Optional[str] = None
) -> None:
    """
    Track payment attempt for fraud prevention
    """
    # Log the payment attempt
    action = "PAYMENT_SUCCESS" if success else "PAYMENT_FAILED"
    details = f"Payment ID: {payment_id}"
    
    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        details=details,
        ip_address=ip_address
    )
    db.add(audit_log)
    db.commit()

def mask_phone_number(phone: str) -> str:
    """
    Mask phone number for privacy (show only last 2 digits)
    """
    if len(phone) >= 2:
        return "*" * (len(phone) - 2) + phone[-2:]
    return phone

def mask_email(email: str) -> str:
    """
    Mask email for privacy
    """
    if "@" in email:
        local_part, domain = email.split("@")
        if len(local_part) > 2:
            masked_local = local_part[0] + "*" * (len(local_part) - 2) + local_part[-1]
            return f"{masked_local}@{domain}"
    return email

def get_user_audit_logs(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20
) -> dict:
    """
    Get audit logs for a user
    """
    query = db.query(AuditLog).filter(AuditLog.user_id == user_id)
    
    # Order by creation date (newest first)
    query = query.order_by(AuditLog.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    logs = query.offset(offset).limit(page_size).all()
    
    return {
        "logs": logs,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(logs) < total_count,
        "has_previous": page > 1
    }