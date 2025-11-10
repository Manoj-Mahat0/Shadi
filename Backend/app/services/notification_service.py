from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import logging
from app.models.chat import Notification, NotificationSettings, FCMTokens
from app.models.user import User
from app.models.discovery import Match
from app.models.chat import Chat, Message
from app.models.discovery import Meeting
from app.models.discovery import Wedding
from app.models.discovery import UserSubscription

# Set up logging
logger = logging.getLogger(__name__)

def create_notification(
    db: Session,
    user_id: int,
    notification_type: str,
    title: str,
    message: str,
    related_id: Optional[int] = None
) -> Notification:
    """
    Create a new notification for a user
    """
    notification = Notification(
        user_id=user_id,
        type=notification_type,
        title=title,
        message=message,
        related_id=related_id
    )
    
    db.add(notification)
    db.commit()
    db.refresh(notification)
    
    # Send the notification based on user settings
    send_notification(db, user_id, notification_type, title, message)
    
    return notification

def get_user_notifications(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20,
    unread_only: bool = False
) -> dict:
    """
    Get notifications for a user
    """
    query = db.query(Notification).filter(Notification.user_id == user_id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    # Order by creation date (newest first)
    query = query.order_by(Notification.created_at.desc())
    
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

def mark_notification_as_read(
    db: Session,
    user_id: int,
    notification_id: int
) -> bool:
    """
    Mark a notification as read
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == user_id
        )
    ).first()
    
    if not notification:
        return False
    
    notification.is_read = True
    db.commit()
    
    return True

def mark_all_notifications_as_read(
    db: Session,
    user_id: int
) -> int:
    """
    Mark all notifications as read for a user
    """
    updated_count = db.query(Notification).filter(
        and_(
            Notification.user_id == user_id,
            Notification.is_read == False
        )
    ).update({"is_read": True})
    
    db.commit()
    
    return updated_count

def delete_notification(
    db: Session,
    user_id: int,
    notification_id: int
) -> bool:
    """
    Delete a notification
    """
    notification = db.query(Notification).filter(
        and_(
            Notification.id == notification_id,
            Notification.user_id == user_id
        )
    ).first()
    
    if not notification:
        return False
    
    db.delete(notification)
    db.commit()
    
    return True

def get_notification_settings(
    db: Session,
    user_id: int
) -> NotificationSettings:
    """
    Get notification settings for a user
    """
    settings = db.query(NotificationSettings).filter(
        NotificationSettings.user_id == user_id
    ).first()
    
    if not settings:
        # Create default settings if they don't exist
        settings = NotificationSettings(
            user_id=user_id,
            push_enabled=True,
            email_enabled=True,
            sms_enabled=True,
            matches_enabled=True,
            messages_enabled=True,
            meetings_enabled=True,
            likes_enabled=True,
            marketing_enabled=True,
            quiet_hours_enabled=True,
            quiet_hours_start="22:00",
            quiet_hours_end="08:00"
        )
        
        db.add(settings)
        db.commit()
        db.refresh(settings)
    
    return settings

def update_notification_settings(
    db: Session,
    user_id: int,
    settings_data: dict
) -> NotificationSettings:
    """
    Update notification settings for a user
    """
    settings = db.query(NotificationSettings).filter(
        NotificationSettings.user_id == user_id
    ).first()
    
    if not settings:
        # Create settings if they don't exist
        settings = NotificationSettings(user_id=user_id)
        db.add(settings)
    
    # Update fields
    for key, value in settings_data.items():
        if hasattr(settings, key) and value is not None:
            setattr(settings, key, value)
    
    settings.updated_at = datetime.now()
    
    db.commit()
    db.refresh(settings)
    
    return settings

def is_quiet_hours(
    db: Session,
    user_id: int
) -> bool:
    """
    Check if current time is within user's quiet hours
    """
    settings = get_notification_settings(db, user_id)
    
    if not settings.quiet_hours_enabled:
        return False
    
    try:
        # Get current time (in 24-hour format)
        current_time = datetime.now().strftime("%H:%M")
        
        # Parse quiet hours
        start_time = settings.quiet_hours_start
        end_time = settings.quiet_hours_end
        
        # Handle overnight quiet hours (e.g., 22:00 to 08:00)
        if start_time > end_time:
            return current_time >= start_time or current_time <= end_time
        else:
            return start_time <= current_time <= end_time
    except Exception as e:
        logger.error(f"Error checking quiet hours: {e}")
        return False

def can_send_notification(
    db: Session,
    user_id: int,
    notification_type: str
) -> bool:
    """
    Check if a notification can be sent based on user settings and quiet hours
    """
    # Check if it's an emergency notification (override quiet hours)
    emergency_types = ["MEETING_REMINDER", "PAYMENT_FAILED", "CHAT_TIMER_EXPIRED"]
    is_emergency = notification_type in emergency_types
    
    # Check quiet hours
    if not is_emergency and is_quiet_hours(db, user_id):
        return False
    
    # Check category-specific settings
    settings = get_notification_settings(db, user_id)
    
    if notification_type == "MATCH" and not settings.matches_enabled:
        return False
    elif notification_type == "MESSAGE" and not settings.messages_enabled:
        return False
    elif notification_type == "MEETING" and not settings.meetings_enabled:
        return False
    elif notification_type == "LIKE" and not settings.likes_enabled:
        return False
    elif notification_type == "MARKETING" and not settings.marketing_enabled:
        return False
    
    return True

def send_push_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    data: Optional[dict] = None
) -> bool:
    """
    Send push notification via FCM
    """
    # Check if push notifications are enabled
    settings = get_notification_settings(db, user_id)
    if not settings.push_enabled:
        return False
    
    # Get FCM tokens for the user
    tokens = db.query(FCMTokens).filter(
        and_(
            FCMTokens.user_id == user_id,
            FCMTokens.is_active == True
        )
    ).all()
    
    if not tokens:
        return False
    
    # In a real implementation, we would send to FCM here
    # For now, we'll just log the attempt
    logger.info(f"Sending push notification to user {user_id}: {title} - {message}")
    
    # Simulate FCM response
    return True

def send_email_notification(
    db: Session,
    user_id: int,
    subject: str,
    body: str
) -> bool:
    """
    Send email notification via SendGrid
    """
    # Check if email notifications are enabled
    settings = get_notification_settings(db, user_id)
    if not settings.email_enabled:
        return False
    
    # Get user email
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    
    # In a real implementation, we would send via SendGrid here
    # For now, we'll just log the attempt
    logger.info(f"Sending email to {user.email}: {subject}")
    
    # Simulate email response
    return True

def send_sms_notification(
    db: Session,
    user_id: int,
    message: str
) -> bool:
    """
    Send SMS notification via Twilio
    """
    # Check if SMS notifications are enabled
    settings = get_notification_settings(db, user_id)
    if not settings.sms_enabled:
        return False
    
    # Get user phone
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return False
    
    # In a real implementation, we would send via Twilio here
    # For now, we'll just log the attempt
    logger.info(f"Sending SMS to {user.phone}: {message}")
    
    # Simulate SMS response
    return True

def send_notification(
    db: Session,
    user_id: int,
    notification_type: str,
    title: str,
    message: str,
    data: Optional[dict] = None
) -> dict:
    """
    Send notification through all enabled channels
    """
    result = {
        "push_sent": False,
        "email_sent": False,
        "sms_sent": False
    }
    
    # Check if notification can be sent
    if not can_send_notification(db, user_id, notification_type):
        return result
    
    # Send push notification
    if notification_type != "MARKETING":  # Don't send marketing push notifications
        result["push_sent"] = send_push_notification(db, user_id, title, message, data)
    
    # Send email notification
    if notification_type in ["MATCH", "MEETING", "SUBSCRIPTION", "PAYMENT", "WEDDING", "MARKETING"]:
        result["email_sent"] = send_email_notification(db, user_id, title, message)
    
    # Send SMS notification (only for critical events)
    if notification_type in ["MEETING_REMINDER", "PAYMENT_CONFIRMATION", "OTP"]:
        result["sms_sent"] = send_sms_notification(db, user_id, message)
    
    return result

def send_match_notification(
    db: Session,
    user_id: int,
    matched_user_name: str
) -> dict:
    """
    Send match notification
    """
    title = "It's a Match! 🎉"
    message = f"You and {matched_user_name} have matched! Start chatting now."
    
    notification = create_notification(db, user_id, "MATCH", title, message)
    
    return send_notification(db, user_id, "MATCH", title, message)

def send_like_notification(
    db: Session,
    user_id: int,
    liker_name: str
) -> dict:
    """
    Send like notification
    """
    title = "New Like"
    message = f"{liker_name} liked your profile"
    
    notification = create_notification(db, user_id, "LIKE", title, message)
    
    return send_notification(db, user_id, "LIKE", title, message)

def send_super_like_notification(
    db: Session,
    user_id: int,
    liker_name: str
) -> dict:
    """
    Send super like notification
    """
    title = "⭐ Super Like Received"
    message = f"⭐ Super Like from {liker_name}!"
    
    notification = create_notification(db, user_id, "LIKE", title, message)
    
    return send_notification(db, user_id, "LIKE", title, message)

def send_message_notification(
    db: Session,
    user_id: int,
    sender_name: str
) -> dict:
    """
    Send new message notification
    """
    title = "New Message"
    message = f"New message from {sender_name}"
    
    notification = create_notification(db, user_id, "MESSAGE", title, message)
    
    return send_notification(db, user_id, "MESSAGE", title, message)

def send_chat_timer_warning(
    db: Session,
    user_id: int,
    minutes_left: int
) -> dict:
    """
    Send chat timer warning notification
    """
    title = "Chat Timer Warning"
    message = f"{minutes_left} minutes left in free chat"
    
    notification = create_notification(db, user_id, "CHAT", title, message)
    
    return send_notification(db, user_id, "CHAT", title, message)

def send_chat_timer_expired(
    db: Session,
    user_id: int
) -> dict:
    """
    Send chat timer expired notification
    """
    title = "Chat Time Ended"
    message = "Chat time ended. Subscribe or meet to continue chatting."
    
    notification = create_notification(db, user_id, "CHAT", title, message)
    
    return send_notification(db, user_id, "CHAT", title, message)

def send_meeting_request_notification(
    db: Session,
    user_id: int,
    requester_name: str
) -> dict:
    """
    Send meeting request notification
    """
    title = "Meeting Request"
    message = f"{requester_name} wants to meet you"
    
    notification = create_notification(db, user_id, "MEETING", title, message)
    
    return send_notification(db, user_id, "MEETING", title, message)

def send_meeting_accepted_notification(
    db: Session,
    user_id: int,
    accepter_name: str
) -> dict:
    """
    Send meeting accepted notification
    """
    title = "Meeting Accepted"
    message = f"{accepter_name} accepted your meeting request"
    
    notification = create_notification(db, user_id, "MEETING", title, message)
    
    return send_notification(db, user_id, "MEETING", title, message)

def send_meeting_reminder(
    db: Session,
    user_id: int,
    meeting_id: int,
    time_until_meeting: str
) -> dict:
    """
    Send meeting reminder notification
    """
    title = "Meeting Reminder"
    message = f"Meeting {time_until_meeting}"
    
    notification = create_notification(db, user_id, "MEETING_REMINDER", title, message, meeting_id)
    
    return send_notification(db, user_id, "MEETING_REMINDER", title, message)

def send_subscription_activated_notification(
    db: Session,
    user_id: int
) -> dict:
    """
    Send subscription activated notification
    """
    title = "Subscription Activated"
    message = "Premium activated! 🎉 Enjoy your premium features."
    
    notification = create_notification(db, user_id, "SUBSCRIPTION", title, message)
    
    return send_notification(db, user_id, "SUBSCRIPTION", title, message)

def send_subscription_expiring_notification(
    db: Session,
    user_id: int,
    days_until_expiry: int
) -> dict:
    """
    Send subscription expiring notification
    """
    if days_until_expiry == 7:
        title = "Subscription Expiring"
        message = "Your subscription expires in 7 days. Renew to continue enjoying premium features."
    elif days_until_expiry == 1:
        title = "Subscription Expiring Tomorrow"
        message = "Your subscription expires tomorrow. Renew now to avoid losing access."
    else:
        return {"push_sent": False, "email_sent": False, "sms_sent": False}
    
    notification = create_notification(db, user_id, "SUBSCRIPTION", title, message)
    
    return send_notification(db, user_id, "SUBSCRIPTION", title, message)

def send_subscription_expired_notification(
    db: Session,
    user_id: int
) -> dict:
    """
    Send subscription expired notification
    """
    title = "Subscription Expired"
    message = "Your subscription has ended. Renew to continue enjoying premium features."
    
    notification = create_notification(db, user_id, "SUBSCRIPTION", title, message)
    
    return send_notification(db, user_id, "SUBSCRIPTION", title, message)

def send_payment_success_notification(
    db: Session,
    user_id: int
) -> dict:
    """
    Send payment success notification
    """
    title = "Payment Confirmed"
    message = "Payment confirmed ✓ Your transaction was successful."
    
    notification = create_notification(db, user_id, "PAYMENT", title, message)
    
    return send_notification(db, user_id, "PAYMENT", title, message)

def send_payment_failed_notification(
    db: Session,
    user_id: int
) -> dict:
    """
    Send payment failed notification
    """
    title = "Payment Failed"
    message = "Payment failed. Please try again or update your payment method."
    
    notification = create_notification(db, user_id, "PAYMENT", title, message)
    
    return send_notification(db, user_id, "PAYMENT", title, message)

def send_refund_processed_notification(
    db: Session,
    user_id: int,
    amount: str
) -> dict:
    """
    Send refund processed notification
    """
    title = "Refund Processed"
    message = f"Refund of {amount} has been initiated and will be processed shortly."
    
    notification = create_notification(db, user_id, "PAYMENT", title, message)
    
    return send_notification(db, user_id, "PAYMENT", title, message)

def send_balance_due_notification(
    db: Session,
    user_id: int,
    days_until_due: int
) -> dict:
    """
    Send balance due notification
    """
    title = "Balance Payment Due"
    message = f"Balance payment due in {days_until_due} days. Please make the payment to avoid service interruption."
    
    notification = create_notification(db, user_id, "PAYMENT", title, message)
    
    return send_notification(db, user_id, "PAYMENT", title, message)

def send_muhurat_confirmed_notification(
    db: Session,
    user_id: int
) -> dict:
    """
    Send muhurat confirmed notification
    """
    title = "Wedding Date Set"
    message = "Wedding date set! 💍 Congratulations on this special milestone."
    
    notification = create_notification(db, user_id, "WEDDING", title, message)
    
    return send_notification(db, user_id, "WEDDING", title, message)

def send_booking_confirmed_notification(
    db: Session,
    user_id: int,
    vendor_name: str
) -> dict:
    """
    Send booking confirmed notification
    """
    title = "Booking Confirmed"
    message = f"Your booking with {vendor_name} has been confirmed successfully."
    
    notification = create_notification(db, user_id, "WEDDING", title, message)
    
    return send_notification(db, user_id, "WEDDING", title, message)

def send_wedding_reminder(
    db: Session,
    user_id: int,
    days_until_wedding: int
) -> dict:
    """
    Send wedding reminder notification
    """
    if days_until_wedding == 30:
        title = "Wedding Reminder"
        message = "30 days to go! Start preparing for your special day."
    elif days_until_wedding == 7:
        title = "Wedding Reminder"
        message = "1 week to go! The big day is approaching!"
    elif days_until_wedding == 0:
        title = "Wedding Day"
        message = "Congratulations! 🎊 Your wedding day has arrived. Wishing you a lifetime of happiness!"
    else:
        return {"push_sent": False, "email_sent": False, "sms_sent": False}
    
    notification = create_notification(db, user_id, "WEDDING", title, message)
    
    return send_notification(db, user_id, "WEDDING", title, message)

def add_fcm_token(
    db: Session,
    user_id: int,
    token: str,
    device_type: str
) -> FCMTokens:
    """
    Add or update FCM token for a user
    """
    # Check if token already exists
    existing_token = db.query(FCMTokens).filter(
        FCMTokens.token == token
    ).first()
    
    if existing_token:
        # Update existing token
        existing_token.user_id = user_id
        existing_token.device_type = device_type
        existing_token.is_active = True
        existing_token.updated_at = datetime.now()
        fcm_token = existing_token
    else:
        # Create new token
        fcm_token = FCMTokens(
            user_id=user_id,
            token=token,
            device_type=device_type,
            is_active=True
        )
        db.add(fcm_token)
    
    db.commit()
    db.refresh(fcm_token)
    
    return fcm_token

def remove_fcm_token(
    db: Session,
    token: str
) -> bool:
    """
    Remove FCM token (mark as inactive)
    """
    fcm_token = db.query(FCMTokens).filter(
        FCMTokens.token == token
    ).first()
    
    if not fcm_token:
        return False
    
    fcm_token.is_active = False
    db.commit()
    
    return True