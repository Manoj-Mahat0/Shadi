from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Chat(Base):
    __tablename__ = "chats"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    name = Column(String(200))  # Optional chat room name
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    match = relationship("Match", back_populates="chat")
    messages = relationship("Message", back_populates="chat")
    timer = relationship("ChatTimer", backref="chat_room", uselist=False)

class Message(Base):
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    chat = relationship("Chat", back_populates="messages")
    sender = relationship("User")

class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(String(50), nullable=False)  # MATCH, MESSAGE, LIKE, etc.
    title = Column(String(200))
    message = Column(Text)
    is_read = Column(Boolean, default=False)
    related_id = Column(Integer)  # ID of related entity (match_id, message_id, etc.)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User")

class ChatTimer(Base):
    __tablename__ = "chat_timers"
    
    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"), nullable=False, unique=True)
    timer_started_at = Column(DateTime, nullable=True)
    timer_expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    chat = relationship("Chat", backref="chat_timer")

class SecurityLog(Base):
    __tablename__ = "security_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    chat_id = Column(Integer, ForeignKey("chats.id"), nullable=False)
    message_content = Column(Text, nullable=False)
    violation_type = Column(String(50))  # PHONE_NUMBER, EMAIL, KEYWORD, etc.
    violation_details = Column(Text)
    action_taken = Column(String(50))  # WARNING, BAN_24H, BAN_7D, BAN_PERMANENT
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User")
    chat = relationship("Chat")

class NotificationSettings(Base):
    __tablename__ = "notification_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Push notifications
    push_enabled = Column(Boolean, default=True)
    
    # Email notifications
    email_enabled = Column(Boolean, default=True)
    
    # SMS notifications
    sms_enabled = Column(Boolean, default=True)
    
    # Category-wise control
    matches_enabled = Column(Boolean, default=True)
    messages_enabled = Column(Boolean, default=True)
    meetings_enabled = Column(Boolean, default=True)
    likes_enabled = Column(Boolean, default=True)
    marketing_enabled = Column(Boolean, default=True)
    
    # Quiet hours
    quiet_hours_enabled = Column(Boolean, default=True)
    quiet_hours_start = Column(String(5), default="22:00")  # 10 PM
    quiet_hours_end = Column(String(5), default="08:00")    # 8 AM
    
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="notification_settings")

class FCMTokens(Base):
    __tablename__ = "fcm_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String(500), nullable=False, unique=True)
    device_type = Column(String(50))  # iOS, Android, Web
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="fcm_tokens")

class BlockedUser(Base):
    __tablename__ = "blocked_users"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    blocked_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String(200))  # Optional reason for blocking
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    blocked_by = relationship("User", foreign_keys=[blocked_by_user_id])

class FraudReport(Base):
    __tablename__ = "fraud_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    reporter_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reported_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String(50))  # Category of fraud (Fake Profile, Spam, etc.)
    details = Column(Text)  # Additional details about the report
    status = Column(String(20), default="PENDING")  # PENDING, RESOLVED, DISMISSED
    created_at = Column(DateTime, server_default=func.now())
    resolved_at = Column(DateTime, nullable=True)
    
    # Relationships
    reporter = relationship("User", foreign_keys=[reporter_user_id])
    reported = relationship("User", foreign_keys=[reported_user_id])