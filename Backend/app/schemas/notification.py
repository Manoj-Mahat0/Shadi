from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class NotificationResponse(BaseModel):
    id: int
    user_id: int
    type: str
    title: Optional[str]
    message: str
    is_read: bool
    related_id: Optional[int]
    created_at: datetime

class NotificationListResponse(BaseModel):
    notifications: List[NotificationResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool

class NotificationSettingsResponse(BaseModel):
    id: int
    user_id: int
    push_enabled: bool
    email_enabled: bool
    sms_enabled: bool
    matches_enabled: bool
    messages_enabled: bool
    meetings_enabled: bool
    likes_enabled: bool
    marketing_enabled: bool
    quiet_hours_enabled: bool
    quiet_hours_start: str
    quiet_hours_end: str
    updated_at: datetime

class NotificationSettingsUpdateRequest(BaseModel):
    push_enabled: Optional[bool] = None
    email_enabled: Optional[bool] = None
    sms_enabled: Optional[bool] = None
    matches_enabled: Optional[bool] = None
    messages_enabled: Optional[bool] = None
    meetings_enabled: Optional[bool] = None
    likes_enabled: Optional[bool] = None
    marketing_enabled: Optional[bool] = None
    quiet_hours_enabled: Optional[bool] = None
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None

class MarkAsReadRequest(BaseModel):
    notification_ids: List[int]

class MarkAllAsReadRequest(BaseModel):
    pass

class DeleteNotificationRequest(BaseModel):
    notification_id: int