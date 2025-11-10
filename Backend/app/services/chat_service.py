from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
import re
from app.models.chat import Chat, Message, ChatTimer, SecurityLog
from app.models.user import User
from app.models.discovery import Match

def start_chat_timer(db: Session, chat_id: int) -> ChatTimer:
    """
    Start the chat timer when the first message is sent
    """
    # Check if timer already exists
    chat_timer = db.query(ChatTimer).filter(ChatTimer.chat_id == chat_id).first()
    
    if not chat_timer:
        # Create new timer
        timer_started_at = datetime.now()
        timer_expires_at = timer_started_at + timedelta(hours=2)  # 2-hour free chat
        
        chat_timer = ChatTimer(
            chat_id=chat_id,
            timer_started_at=timer_started_at,
            timer_expires_at=timer_expires_at,
            is_active=True
        )
        db.add(chat_timer)
    else:
        # If timer exists but is not active, activate it
        if not chat_timer.is_active:
            timer_started_at = datetime.now()
            timer_expires_at = timer_started_at + timedelta(hours=2)
            
            chat_timer.timer_started_at = timer_started_at
            chat_timer.timer_expires_at = timer_expires_at
            chat_timer.is_active = True
    
    db.commit()
    db.refresh(chat_timer)
    
    return chat_timer

def get_chat_timer_status(db: Session, chat_id: int) -> dict:
    """
    Get the current status of the chat timer
    """
    chat_timer = db.query(ChatTimer).filter(ChatTimer.chat_id == chat_id).first()
    
    if not chat_timer or not chat_timer.is_active:
        return {
            "chat_id": chat_id,
            "timer_started": False,
            "timer_active": False,
            "time_remaining_seconds": None,
            "time_remaining_formatted": None,
            "expires_at": None,
            "warning_threshold": False
        }
    
    now = datetime.now()
    time_remaining = chat_timer.timer_expires_at - now
    
    if time_remaining.total_seconds() <= 0:
        # Timer has expired
        return {
            "chat_id": chat_id,
            "timer_started": True,
            "timer_active": False,
            "time_remaining_seconds": 0,
            "time_remaining_formatted": "00:00:00",
            "expires_at": chat_timer.timer_expires_at,
            "warning_threshold": True
        }
    
    # Format time remaining
    total_seconds = int(time_remaining.total_seconds())
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    seconds = total_seconds % 60
    
    time_remaining_formatted = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    warning_threshold = total_seconds <= 600  # 10 minutes
    
    return {
        "chat_id": chat_id,
        "timer_started": True,
        "timer_active": True,
        "time_remaining_seconds": total_seconds,
        "time_remaining_formatted": time_remaining_formatted,
        "expires_at": chat_timer.timer_expires_at,
        "warning_threshold": warning_threshold
    }

def detect_phone_numbers(text: str) -> List[str]:
    """
    Detect phone numbers in text using various patterns
    """
    violations = []
    
    # Numeric patterns
    numeric_patterns = [
        r'\d{10}',  # 10 consecutive digits
        r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',  # 3-3-4 with separators
        r'\+91[-.\s]?\d{10}'  # Indian format with country code
    ]
    
    for pattern in numeric_patterns:
        matches = re.findall(pattern, text)
        violations.extend(matches)
    
    # Text patterns (simplified detection)
    text_patterns = [
        r'nine eight seven six five',
        r'eight seven six five four',
        r'seven six five four three',
        r'six five four three two',
        r'five four three two one',
        r'triple \w+',  # e.g., "triple nine"
        r'double \w+',  # e.g., "double five"
    ]
    
    for pattern in text_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        violations.extend(matches)
    
    return violations

def detect_contact_keywords(text: str) -> List[str]:
    """
    Detect contact-related keywords in text
    """
    keywords = [
        'call me', 'whatsapp', 'contact',
        'phone', 'number', 'mobile',
        'email', 'gmail', 'instagram',
        'facebook', 'twitter', 'snapchat',
        'telegram', 'wechat', 'viber'
    ]
    
    violations = []
    text_lower = text.lower()
    
    for keyword in keywords:
        if keyword in text_lower:
            violations.append(keyword)
    
    return violations

def validate_message_content(db: Session, user_id: int, chat_id: int, content: str) -> dict:
    """
    Validate message content for prohibited contact information
    """
    violations = []
    
    # Check for phone numbers
    phone_violations = detect_phone_numbers(content)
    if phone_violations:
        violations.extend([f"Phone number detected: {v}" for v in phone_violations])
    
    # Check for contact keywords
    keyword_violations = detect_contact_keywords(content)
    if keyword_violations:
        violations.extend([f"Contact keyword detected: {v}" for v in keyword_violations])
    
    is_valid = len(violations) == 0
    
    # Log violations
    if not is_valid:
        violation_details = "; ".join(violations)
        violation_type = "PHONE_NUMBER" if phone_violations else "KEYWORD"
        
        security_log = SecurityLog(
            user_id=user_id,
            chat_id=chat_id,
            message_content=content,
            violation_type=violation_type,
            violation_details=violation_details
        )
        db.add(security_log)
        db.commit()
        
        # Check user's violation count
        violation_count = db.query(SecurityLog).filter(SecurityLog.user_id == user_id).count()
        
        # Determine action based on violation count
        action_required = None
        if violation_count == 1:
            action_required = "WARNING"
        elif violation_count == 3:
            action_required = "BAN_24H"
        elif violation_count == 5:
            action_required = "BAN_7D"
        elif violation_count >= 10:
            action_required = "BAN_PERMANENT"
        
        warning_message = f"Warning: Contact information detected. This violates our policy. Violation #{violation_count}"
        
        return {
            "is_valid": False,
            "violations": violations,
            "warning_message": warning_message,
            "action_required": action_required
        }
    
    return {
        "is_valid": True,
        "violations": [],
        "warning_message": None,
        "action_required": None
    }

def send_message(db: Session, sender_id: int, chat_id: int, content: str) -> Tuple[Message, bool]:
    """
    Send a message in a chat with validation and timer checks
    """
    # Verify user is part of the chat
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise ValueError("Chat not found")
    
    match = db.query(Match).filter(Match.id == chat.match_id).first()
    if not match or (match.user1_id != sender_id and match.user2_id != sender_id):
        raise ValueError("You're not part of this chat")
    
    # Validate message content
    validation_result = validate_message_content(db, sender_id, chat_id, content)
    if not validation_result["is_valid"]:
        # Log the violation but still allow the message to be sent
        # In a real implementation, you might want to block the message
        pass
    
    # Check if timer has expired
    timer_status = get_chat_timer_status(db, chat_id)
    if timer_status["timer_started"] and not timer_status["timer_active"]:
        # Timer has expired - check if user has taken action
        # For now, we'll allow the message but indicate the timer has expired
        pass
    
    # Start timer on first message
    if not timer_status["timer_started"]:
        start_chat_timer(db, chat_id)
    
    # Create message
    message = Message(
        chat_id=chat_id,
        sender_id=sender_id,
        content=content
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    
    # Update chat updated_at timestamp
    chat.updated_at = datetime.now()
    db.commit()
    
    return message, validation_result["is_valid"]

def get_user_chats(db: Session, user_id: int, page: int = 1, page_size: int = 20) -> dict:
    """
    Get all chats for a user
    """
    # Get matches for the user
    matches_query = db.query(Match).filter(
        or_(Match.user1_id == user_id, Match.user2_id == user_id)
    )
    
    # Get chat IDs from matches
    match_ids = [match.id for match in matches_query.all()]
    
    # Get chats for those matches
    query = db.query(Chat).filter(Chat.match_id.in_(match_ids))
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    chats = query.offset(offset).limit(page_size).all()
    
    return {
        "chats": chats,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(chats) < total_count,
        "has_previous": page > 1
    }

def get_chat_messages(db: Session, chat_id: int, user_id: int, page: int = 1, page_size: int = 50) -> dict:
    """
    Get messages for a specific chat
    """
    # Verify user is part of the chat
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise ValueError("Chat not found")
    
    match = db.query(Match).filter(Match.id == chat.match_id).first()
    if not match or (match.user1_id != user_id and match.user2_id != user_id):
        raise ValueError("You're not part of this chat")
    
    # Get messages
    query = db.query(Message).filter(Message.chat_id == chat_id).order_by(Message.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    messages = query.offset(offset).limit(page_size).all()
    
    # Mark messages as read (except those sent by the current user)
    for message in messages:
        if message.sender_id != user_id and not message.is_read:
            message.is_read = True
    
    db.commit()
    
    return {
        "chat": chat,
        "messages": messages,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(messages) < total_count,
        "has_previous": page > 1
    }

def send_typing_indicator(db: Session, user_id: int, chat_id: int, is_typing: bool) -> bool:
    """
    Send typing indicator (placeholder for real-time functionality)
    """
    # In a real implementation, this would send a real-time event
    # For now, we'll just log it or return True
    return True

def get_user_violations(db: Session, user_id: int) -> List[SecurityLog]:
    """
    Get all security violations for a user
    """
    return db.query(SecurityLog).filter(SecurityLog.user_id == user_id).order_by(SecurityLog.created_at.desc()).all()

def is_user_banned(db: Session, user_id: int) -> bool:
    """
    Check if user is currently banned
    """
    # In a real implementation, you would check ban status
    # For now, we'll return False
    return False