from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class MessageValidationRequest(BaseModel):
    message_content: str
    chat_id: int

class MessageValidationResponse(BaseModel):
    is_valid: bool
    violations: List[str]
    action_required: Optional[str]  # WARNING, BLOCK, BAN_24H, BAN_7D, BAN_PERMANENT

class ViolationResponse(BaseModel):
    id: int
    user_id: int
    chat_id: int
    message_content: str
    violation_type: str  # PHONE_NUMBER, EMAIL, KEYWORD, etc.
    violation_details: str
    action_taken: str  # WARNING, BAN_24H, BAN_7D, BAN_PERMANENT
    created_at: datetime

class ViolationListResponse(BaseModel):
    violations: List[ViolationResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool

class FraudReportRequest(BaseModel):
    reported_user_id: int
    reason: str  # Fake Profile, Spam, etc.
    details: str

class FraudReportResponse(BaseModel):
    id: int
    reporter_user_id: int
    reported_user_id: int
    reason: str
    details: str
    status: str
    created_at: datetime
    resolved_at: Optional[datetime]

class SecurityLogResponse(BaseModel):
    id: int
    user_id: int
    chat_id: Optional[int]
    message_content: str
    violation_type: str
    violation_details: str
    action_taken: str
    created_at: datetime

class AuditLogResponse(BaseModel):
    id: int
    user_id: int
    action: str  # REGISTER, EMAIL_VERIFY, PHONE_VERIFY, etc.
    details: Optional[str]
    ip_address: Optional[str]
    created_at: datetime

class PasswordValidationRequest(BaseModel):
    password: str

class PasswordValidationResponse(BaseModel):
    is_valid: bool
    requirements: List[str]  # List of requirements that failed

class LoginAttemptRequest(BaseModel):
    email: str
    password: str
    ip_address: Optional[str] = None

class LoginAttemptResponse(BaseModel):
    success: bool
    message: str
    token: Optional[str]
    user_id: Optional[int]