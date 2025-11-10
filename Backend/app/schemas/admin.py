from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class AdminLoginRequest(BaseModel):
    email: str
    password: str

class AdminLoginResponse(BaseModel):
    access_token: str
    token_type: str
    admin_id: int
    full_name: str
    is_super_admin: bool

class DashboardStatsResponse(BaseModel):
    # User Statistics
    total_users: int
    new_users_today: int
    new_users_week: int
    new_users_month: int
    active_users: int
    suspended_users: int
    deleted_users: int
    
    # Profile Statistics
    total_profiles: int
    completed_profiles: int
    incomplete_profiles: int
    profile_completion_rate: float
    
    # Verification Statistics
    email_verified: int
    phone_verified: int
    photo_verified: int
    id_verified: int
    
    # Revenue Statistics
    total_revenue: int  # In smallest currency unit (paise/cents)
    revenue_this_month: int
    subscription_revenue: int
    booking_revenue: int
    
    # Engagement Metrics
    total_matches: int
    active_chats: int
    meetings_scheduled: int
    weddings_planned: int

class UserListResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str
    gender: str
    date_of_birth: datetime
    is_email_verified: bool
    is_phone_verified: bool
    status: str
    created_at: datetime
    updated_at: datetime

class UserListPaginationResponse(BaseModel):
    users: List[UserListResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool

class UserActionRequest(BaseModel):
    action: str  # suspend, activate, delete
    duration_days: Optional[int] = None  # For suspension duration
    reason: Optional[str] = None

class UserActionResponse(BaseModel):
    success: bool
    message: str

class ReportListResponse(BaseModel):
    id: int
    reported_user_id: int
    reported_by_user_id: int
    reason: str
    evidence: Optional[str]
    status: str  # Pending, Reviewed, Resolved
    priority: str  # High, Medium, Low
    created_at: datetime
    updated_at: datetime

class ReportListPaginationResponse(BaseModel):
    reports: List[ReportListResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool

class ReportActionRequest(BaseModel):
    action: str  # resolve, suspend, delete, warn, dismiss, police
    duration_days: Optional[int] = None  # For suspension duration
    message: Optional[str] = None  # For warning messages
    reason: Optional[str] = None

class ReportActionResponse(BaseModel):
    success: bool
    message: str

class AnalyticsDataResponse(BaseModel):
    # User Growth Data
    user_registrations_last_30_days: List[dict]  # [{date: count}, ...]
    profile_completions_last_30_days: List[dict]  # [{date: count}, ...]
    
    # Match Success Rate Data
    likes_to_matches_ratio: float
    matches_to_meetings_ratio: float
    meetings_to_weddings_ratio: float
    
    # Revenue Data
    daily_revenue_last_30_days: List[dict]  # [{date: amount}, ...]
    subscription_revenue_breakdown: dict  # {plan_type: amount}
    booking_revenue_breakdown: dict  # {category: amount}

class AuditLogResponse(BaseModel):
    id: int
    user_id: int
    action: str
    details: Optional[str]
    ip_address: Optional[str]
    created_at: datetime

class AuditLogPaginationResponse(BaseModel):
    logs: List[AuditLogResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool