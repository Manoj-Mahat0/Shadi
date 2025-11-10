from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.discovery import Like, Match, Skip
from app.models.chat import Chat, Message, Notification
from app.models.user import User
from app.models.profile import Profile

def check_mutual_like(db: Session, user_id: int, liked_user_id: int) -> bool:
    """
    Check if there's a mutual like between two users
    """
    # Check if the liked user has also liked the current user
    mutual_like = db.query(Like).filter(
        Like.user_id == liked_user_id,
        Like.liked_user_id == user_id
    ).first()
    
    return mutual_like is not None

def create_match(db: Session, user1_id: int, user2_id: int) -> Match:
    """
    Create a match between two users
    """
    # Ensure consistent ordering to avoid duplicates
    min_user_id = min(user1_id, user2_id)
    max_user_id = max(user1_id, user2_id)
    
    # Check if match already exists
    existing_match = db.query(Match).filter(
        Match.user1_id == min_user_id,
        Match.user2_id == max_user_id
    ).first()
    
    if existing_match:
        return existing_match
    
    # Create match
    match = Match(
        user1_id=min_user_id,
        user2_id=max_user_id
    )
    db.add(match)
    db.flush()  # Get the match ID before committing
    
    # Create chat room for the match
    chat = Chat(
        match_id=match.id,
        name=f"Chat between {min_user_id} and {max_user_id}"
    )
    db.add(chat)
    
    # Create notifications for both users
    user1 = db.query(User).filter(User.id == min_user_id).first()
    user2 = db.query(User).filter(User.id == max_user_id).first()
    
    if user1 and user2:
        notification1 = Notification(
            user_id=min_user_id,
            type="MATCH",
            title="It's a Match!",
            message=f"You matched with {user2.full_name}!",
            related_id=match.id
        )
        db.add(notification1)
        
        notification2 = Notification(
            user_id=max_user_id,
            type="MATCH",
            title="It's a Match!",
            message=f"You matched with {user1.full_name}!",
            related_id=match.id
        )
        db.add(notification2)
    
    db.commit()
    db.refresh(match)
    
    return match

def like_profile(db: Session, current_user_id: int, liked_user_id: int, is_super_like: bool = False) -> dict:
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
    
    # Check daily like limit for free users (50/day)
    # For simplicity, we'll check likes created today
    today = datetime.now().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    
    daily_like_count = db.query(Like).filter(
        Like.user_id == current_user_id,
        Like.created_at >= start_of_day
    ).count()
    
    # Assuming free users have a limit of 50 likes per day
    # In a real implementation, you'd check user's subscription status
    like_limit = 50  # Default limit for free users
    if daily_like_count >= like_limit:
        raise ValueError(f"Daily like limit reached ({like_limit} likes per day)")
    
    # Create like
    like = Like(
        user_id=current_user_id,
        liked_user_id=liked_user_id
    )
    db.add(like)
    db.flush()  # Get the like ID before checking for match
    
    # Create notification for the liked user
    current_user = db.query(User).filter(User.id == current_user_id).first()
    if current_user:
        notification = Notification(
            user_id=liked_user_id,
            type="LIKE" if not is_super_like else "SUPER_LIKE",
            title="New Like" if not is_super_like else "New Super Like",
            message=f"{current_user.full_name} liked your profile!",
            related_id=like.id
        )
        db.add(notification)
    
    # Check for mutual like (match)
    is_match = check_mutual_like(db, current_user_id, liked_user_id)
    
    match = None
    if is_match:
        # Create match
        match = create_match(db, current_user_id, liked_user_id)
    
    db.commit()
    
    return {
        "success": True,
        "is_match": is_match,
        "match": match.id if match else None,
        "message": "Profile liked successfully" + (" and matched!" if is_match else "")
    }

def get_user_matches(db: Session, user_id: int, page: int = 1, page_size: int = 20) -> dict:
    """
    Get all matches for a user
    """
    # Query matches where user is either user1 or user2
    query = db.query(Match).filter(
        or_(
            Match.user1_id == user_id,
            Match.user2_id == user_id
        )
    )
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    matches = query.offset(offset).limit(page_size).all()
    
    return {
        "matches": matches,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(matches) < total_count,
        "has_previous": page > 1
    }

def get_match_details(db: Session, match_id: int, user_id: int) -> Optional[dict]:
    """
    Get details of a specific match
    """
    # Verify user is part of the match
    match = db.query(Match).filter(
        Match.id == match_id,
        or_(
            Match.user1_id == user_id,
            Match.user2_id == user_id
        )
    ).first()
    
    if not match:
        return None
    
    # Get chat and messages
    chat = db.query(Chat).filter(Chat.match_id == match.id).first()
    messages = []
    if chat:
        messages = db.query(Message).filter(Message.chat_id == chat.id).order_by(Message.created_at).all()
    
    return {
        "match": match,
        "chat": chat,
        "messages": messages
    }

def unmatch(db: Session, match_id: int, user_id: int) -> bool:
    """
    Unmatch (delete) a match
    """
    # Verify user is part of the match
    match = db.query(Match).filter(
        Match.id == match_id,
        or_(
            Match.user1_id == user_id,
            Match.user2_id == user_id
        )
    ).first()
    
    if not match:
        raise ValueError("Match not found or you're not part of this match")
    
    # Delete associated chat and messages
    chat = db.query(Chat).filter(Chat.match_id == match.id).first()
    if chat:
        # Delete messages first
        db.query(Message).filter(Message.chat_id == chat.id).delete()
        # Delete chat
        db.delete(chat)
    
    # Delete the match
    db.delete(match)
    db.commit()
    
    # Create notification for the other user
    other_user_id = match.user1_id if match.user2_id == user_id else match.user2_id
    current_user = db.query(User).filter(User.id == user_id).first()
    if current_user:
        notification = Notification(
            user_id=other_user_id,
            type="UNMATCH",
            title="Match Ended",
            message=f"{current_user.full_name} has unmatched you.",
            related_id=match_id
        )
        db.add(notification)
        db.commit()
    
    return True

def undo_like(db: Session, user_id: int, liked_user_id: int) -> bool:
    """
    Undo a like (premium feature - 5/day limit)
    """
    # Check if user is trying to undo their own like
    if user_id == liked_user_id:
        raise ValueError("Cannot undo like for your own profile")
    
    # Check if like exists
    like = db.query(Like).filter(
        Like.user_id == user_id,
        Like.liked_user_id == liked_user_id
    ).first()
    
    if not like:
        raise ValueError("Like not found")
    
    # Check daily undo limit (5/day for premium users)
    # For simplicity, we'll check undo actions today
    today = datetime.now().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    
    # In a real implementation, you'd check if user is premium
    # For now, we'll allow undo for demonstration
    daily_undo_count = 0  # Would be implemented in a real system
    
    if daily_undo_count >= 5:
        raise ValueError("Daily undo limit reached (5 undos per day for premium users)")
    
    # Delete the like
    db.delete(like)
    db.commit()
    
    return True

def send_message(db: Session, sender_id: int, chat_id: int, content: str) -> Message:
    """
    Send a message in a chat
    """
    # Verify user is part of the chat
    chat = db.query(Chat).filter(Chat.id == chat_id).first()
    if not chat:
        raise ValueError("Chat not found")
    
    match = db.query(Match).filter(Match.id == chat.match_id).first()
    if not match or (match.user1_id != sender_id and match.user2_id != sender_id):
        raise ValueError("You're not part of this chat")
    
    # Create message
    message = Message(
        chat_id=chat_id,
        sender_id=sender_id,
        content=content
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    
    # Create notification for the other user
    other_user_id = match.user1_id if match.user2_id == sender_id else match.user2_id
    sender = db.query(User).filter(User.id == sender_id).first()
    if sender:
        notification = Notification(
            user_id=other_user_id,
            type="MESSAGE",
            title="New Message",
            message=f"New message from {sender.full_name}",
            related_id=message.id
        )
        db.add(notification)
        db.commit()
    
    return message

def get_user_notifications(db: Session, user_id: int, page: int = 1, page_size: int = 20) -> dict:
    """
    Get notifications for a user
    """
    query = db.query(Notification).filter(Notification.user_id == user_id)
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    notifications = query.offset(offset).limit(page_size).all()
    
    return {
        "notifications": notifications,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(notifications) < total_count,
        "has_previous": page > 1
    }

def mark_notification_as_read(db: Session, notification_id: int, user_id: int) -> bool:
    """
    Mark a notification as read
    """
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == user_id
    ).first()
    
    if not notification:
        raise ValueError("Notification not found")
    
    notification.is_read = True
    db.commit()
    
    return True