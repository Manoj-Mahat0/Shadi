from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ChatResponse(BaseModel):
    id: int
    match_id: int
    name: Optional[str]
    created_at: datetime
    updated_at: datetime

class MessageCreate(BaseModel):
    chat_id: int
    content: str = Field(..., min_length=1, max_length=1000)

class MessageResponse(BaseModel):
    id: int
    chat_id: int
    sender_id: int
    content: str
    is_read: bool
    created_at: datetime

class ChatMessagesResponse(BaseModel):
    chat: ChatResponse
    messages: List[MessageResponse]

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    type: str
    title: Optional[str]
    message: str
    is_read: bool
    related_id: Optional[int]
    created_at: datetime

class MatchResponse(BaseModel):
    id: int
    user1_id: int
    user2_id: int
    created_at: datetime
    chat: Optional[ChatResponse]

class MatchesResponse(BaseModel):
    matches: List[MatchResponse]
    total_count: int

class MatchDetailResponse(BaseModel):
    id: int
    user1_id: int
    user2_id: int
    created_at: datetime
    chat: Optional[ChatResponse]
    messages: List[MessageResponse]

class UnmatchResponse(BaseModel):
    message: str
    success: bool

class ChatTimerResponse(BaseModel):
    id: int
    chat_id: int
    timer_started_at: Optional[datetime]
    timer_expires_at: Optional[datetime]
    is_active: bool
    created_at: datetime
    updated_at: datetime

class TimerStatusResponse(BaseModel):
    chat_id: int
    timer_started: bool
    timer_active: bool
    time_remaining_seconds: Optional[int]
    time_remaining_formatted: Optional[str]
    expires_at: Optional[datetime]
    warning_threshold: bool  # True if <= 10 minutes remaining

class MessageValidateRequest(BaseModel):
    chat_id: int
    content: str = Field(..., min_length=1, max_length=1000)

class MessageValidateResponse(BaseModel):
    is_valid: bool
    violations: List[str]
    warning_message: Optional[str]
    action_required: Optional[str]

class TypingIndicatorRequest(BaseModel):
    chat_id: int
    is_typing: bool
class SecurityLogResponse(BaseModel):
    id: int
    user_id: int
    chat_id: int
    violation_type: str
    violation_details: Optional[str]
    action_taken: str
    created_at: datetime

class ChatListResponse(BaseModel):
    chats: List[ChatResponse]
    total_count: int