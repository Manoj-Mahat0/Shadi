from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ProfileFilter(BaseModel):
    min_age: Optional[int] = Field(None, ge=18, le=100)
    max_age: Optional[int] = Field(None, ge=18, le=100)
    min_height: Optional[int] = Field(None, ge=100, le=300)  # in cm
    max_height: Optional[int] = Field(None, ge=100, le=300)  # in cm
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    education_level: Optional[str] = Field(None, max_length=100)
    min_income: Optional[float] = Field(None, ge=0)
    max_income: Optional[float] = Field(None, ge=0)
    religion: Optional[str] = Field(None, max_length=100)
    caste: Optional[str] = Field(None, max_length=100)

class DiscoverProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    age: int
    city: Optional[str]
    state: Optional[str]
    education: Optional[str]
    occupation: Optional[str]
    religion: Optional[str]
    caste: Optional[str]
    height: Optional[int]
    compatibility_score: float  # 0.0 to 100.0
    is_verified: bool
    is_online: bool
    primary_photo_url: Optional[str]
    created_at: datetime

class DiscoverProfilesResponse(BaseModel):
    profiles: List[DiscoverProfileResponse]
    total_count: int
    page: int
    page_size: int
    has_next: bool
    has_previous: bool

class LikeRequest(BaseModel):
    liked_user_id: int

class LikeResponse(BaseModel):
    message: str
    is_match: bool  # True if this like creates a match
    success: bool

class SkipRequest(BaseModel):
    skipped_user_id: int

class SkipResponse(BaseModel):
    message: str
    success: bool

class BlockRequest(BaseModel):
    blocked_user_id: int
    reason: Optional[str] = Field(None, max_length=200)

class BlockResponse(BaseModel):
    message: str
    success: bool

class ReportRequest(BaseModel):
    reported_user_id: int
    reason: str = Field(..., max_length=50)  # Category of report
    details: Optional[str] = Field(None, max_length=1000)  # Additional details

class ReportResponse(BaseModel):
    message: str
    success: bool

class MeetingRequest(BaseModel):
    match_id: int
    proposed_date: datetime
    proposed_time: str = Field(..., pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')  # HH:MM format
    message: Optional[str] = Field(None, max_length=1000)

class MeetingResponse(BaseModel):
    id: int
    match_id: int
    requester_user_id: int
    responder_user_id: int
    meeting_number: int
    proposed_date: datetime
    proposed_time: str
    location: str
    message: Optional[str]
    status: str
    response_message: Optional[str]
    counter_proposal_date: Optional[datetime]
    counter_proposal_time: Optional[str]
    counter_proposal_location: Optional[str]
    created_at: datetime
    updated_at: datetime

class MeetingListResponse(BaseModel):
    meetings: List[MeetingResponse]
    total_count: int

class MeetingRespondRequest(BaseModel):
    response: str = Field(..., pattern=r'^(ACCEPT|REJECT|COUNTER)$')  # ACCEPT, REJECT, COUNTER
    response_message: Optional[str] = Field(None, max_length=1000)
    counter_proposal_date: Optional[datetime] = None
    counter_proposal_time: Optional[str] = Field(None, pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')

class MeetingRespondResponse(BaseModel):
    message: str
    success: bool
    meeting_status: str

class MeetingRescheduleRequest(BaseModel):
    new_date: datetime
    new_time: str = Field(..., pattern=r'^([0-1]?[0-9]|2[0-3]):[0-5][0-9]$')
    message: Optional[str] = Field(None, max_length=1000)

class MeetingRescheduleResponse(BaseModel):
    message: str
    success: bool

class MeetingCancelRequest(BaseModel):
    reason: Optional[str] = Field(None, max_length=500)

class MeetingCancelResponse(BaseModel):
    message: str
    success: bool

class MeetingDetailResponse(BaseModel):
    id: int
    match_id: int
    requester_user_id: int
    responder_user_id: int
    meeting_number: int
    proposed_date: datetime
    proposed_time: str
    location: str
    message: Optional[str]
    status: str
    response_message: Optional[str]
    counter_proposal_date: Optional[datetime]
    counter_proposal_time: Optional[str]
    counter_proposal_location: Optional[str]
    created_at: datetime
    updated_at: datetime
    calendar_event: Optional[dict]  # Simplified calendar event info

class MeetingFeedbackRequest(BaseModel):
    rating: int = Field(..., ge=1, le=5)  # 1-5 stars
    decision: str = Field(..., pattern=r'^(INTERESTED|NOT_INTERESTED|READY_FOR_FAMILY)$')
    comments: Optional[str] = Field(None, max_length=1000)
    red_flags: Optional[str] = Field(None, max_length=500)

class MeetingFeedbackResponse(BaseModel):
    id: int
    meeting_id: int
    user_id: int
    rating: Optional[int]
    decision: Optional[str]
    comments: Optional[str]
    red_flags: Optional[str]
    submitted_at: datetime

class MeetingFeedbackStatusResponse(BaseModel):
    meeting_id: int
    user1_submitted: bool
    user2_submitted: bool
    user1_decision: Optional[str]
    user2_decision: Optional[str]
    final_decision: Optional[str]  # BOTH_INTERESTED, CONNECTION_ENDED, PENDING
    deadline_passed: bool

class SubmitFeedbackResponse(BaseModel):
    message: str
    success: bool
    final_decision: Optional[str]

class FamilyInquiryCreate(BaseModel):
    match_id: int
    family_background: str
    financial_expectations: str
    living_arrangements: str
    career_plans: str
    children_planning: str
    religious_practices: str
    special_requirements: Optional[str]

class FamilyInquiryUpdate(BaseModel):
    family_background: Optional[str]
    financial_expectations: Optional[str]
    living_arrangements: Optional[str]
    career_plans: Optional[str]
    children_planning: Optional[str]
    religious_practices: Optional[str]
    special_requirements: Optional[str]

class FamilyInquiryResponse(BaseModel):
    id: int
    match_id: int
    initiator_user_id: int
    family_background: str
    financial_expectations: str
    living_arrangements: str
    career_plans: str
    children_planning: str
    religious_practices: str
    special_requirements: Optional[str]
    status: str
    revision_count: int
    created_at: datetime
    updated_at: datetime

class InquiryRevisionCreate(BaseModel):
    family_inquiry_id: int
    changes_suggested: str
    comments: Optional[str]

class InquiryRevisionResponse(BaseModel):
    id: int
    family_inquiry_id: int
    reviser_user_id: int
    changes_suggested: str
    comments: Optional[str]
    revision_number: int
    created_at: datetime

class FamilyInquiryApproveResponse(BaseModel):
    message: str
    success: bool
    meeting_3_unlocked: bool

class FamilyMeetingCreate(BaseModel):
    match_id: int
    proposed_date: datetime
    venue_type: str
    dietary_preferences: str
    special_requirements: Optional[str]

class FamilyMeetingAttendeeCreate(BaseModel):
    family_meeting_id: int
    full_name: str
    relationship: str
    family_side: str

class FamilyMeetingAttendeeResponse(BaseModel):
    id: int
    family_meeting_id: int
    user_id: int
    full_name: str
    relationship: str
    family_side: str
    is_confirmed: bool
    created_at: datetime

class FamilyMeetingResponse(BaseModel):
    id: int
    match_id: int
    proposed_date: datetime
    venue_type: str
    dietary_preferences: str
    special_requirements: Optional[str]
    status: str
    created_at: datetime
    updated_at: datetime
    attendees: List[FamilyMeetingAttendeeResponse]

class FamilyMeetingConfirmRequest(BaseModel):
    attendee_ids: List[int]  # List of attendee IDs to confirm

class FamilyMeetingConfirmResponse(BaseModel):
    message: str
    success: bool
    meeting_confirmed: bool

class FamilyMeetingFeedbackCreate(BaseModel):
    overall_impression: int = Field(..., ge=1, le=5)  # 1-5 stars
    decision: str = Field(..., pattern=r'^(PROCEED|MORE_TIME|NOT_COMPATIBLE)$')
    concerns: Optional[str]
    next_steps: Optional[str]

class FamilyMeetingFeedbackResponse(BaseModel):
    message: str
    success: bool
    engagement_unlocked: bool

class MuhuratCalendarRequest(BaseModel):
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    month: Optional[int]
    year: Optional[int]

class CalendarDateResponse(BaseModel):
    id: int
    date: datetime
    auspiciousness_score: int
    nakshatra: str
    tithi: str
    is_auspicious: bool
    inauspicious_periods: Optional[str]
    recommendations: Optional[str]
    created_at: datetime

class AstrologerConsultationRequest(BaseModel):
    wedding_id: int
    groom_dob: datetime
    groom_time_of_birth: str
    groom_place_of_birth: str
    bride_dob: datetime
    bride_time_of_birth: str
    bride_place_of_birth: str
    questions: Optional[str]

class AstrologerConsultationResponse(BaseModel):
    id: int
    wedding_id: int
    consultation_date: Optional[datetime]
    astrologer_id: Optional[int]
    status: str
    cost: int
    created_at: datetime

class ConfirmMuhuratRequest(BaseModel):
    wedding_id: int
    muhurat_date: datetime
    muhurat_location: str

class ConfirmMuhuratResponse(BaseModel):
    message: str
    success: bool
    wedding_confirmed: bool

class ChangeMuhuratRequest(BaseModel):
    new_date: datetime
    new_location: str
    reason: Optional[str]

class ChangeMuhuratResponse(BaseModel):
    message: str
    success: bool
    change_fee: int  # 0 if no fee, 5000 if fee applies

class WeddingResponse(BaseModel):
    id: int
    match_id: int
    muhurat_date: Optional[datetime]
    muhurat_location: Optional[str]
    is_confirmed: bool
    confirmation_date: Optional[datetime]
    created_at: datetime
    updated_at: datetime

class VendorResponse(BaseModel):
    id: int
    name: str
    category: str
    location: Optional[str]
    city: Optional[str]
    area: Optional[str]
    capacity_min: Optional[int]
    capacity_max: Optional[int]
    rating: Optional[int]
    review_count: int
    photo_gallery: Optional[str]
    virtual_tour_url: Optional[str]
    description: Optional[str]
    is_verified: bool
    created_at: datetime
    updated_at: datetime

class VendorPackageResponse(BaseModel):
    id: int
    vendor_id: int
    name: str
    description: Optional[str]
    price: int
    guest_count_min: Optional[int]
    guest_count_max: Optional[int]
    included_services: Optional[str]
    duration: Optional[str]
    created_at: datetime

class VendorListResponse(BaseModel):
    vendors: List[VendorResponse]
    total_count: int

class VendorFilterRequest(BaseModel):
    category: Optional[str]
    city: Optional[str]
    area: Optional[str]
    capacity_min: Optional[int]
    capacity_max: Optional[int]
    min_rating: Optional[int]
    max_price: Optional[int]
    wedding_date: Optional[datetime]

class VendorChatRequest(BaseModel):
    booking_id: int
    message: str

class VendorChatResponse(BaseModel):
    id: int
    booking_id: int
    user_id: int
    vendor_id: int
    message: str
    is_from_user: bool
    created_at: datetime

class QuoteRequestCreate(BaseModel):
    wedding_id: int
    vendor_id: int
    guest_count: int
    meal_type: Optional[str] = Field(None, max_length=100)
    cuisine_preferences: Optional[List[str]] = None
    dietary: Optional[List[str]] = None
    special_requirements: Optional[str] = None
    budget_range_min: Optional[int] = None
    budget_range_max: Optional[int] = None
    timeline: Optional[str] = Field(None, max_length=100)

class QuoteRequestResponse(BaseModel):
    id: int
    wedding_id: int
    vendor_id: int
    guest_count: int
    meal_type: Optional[str]
    cuisine_preferences: Optional[List[str]]
    dietary: Optional[List[str]]
    special_requirements: Optional[str]
    budget_range_min: Optional[int]
    budget_range_max: Optional[int]
    timeline: Optional[str]
    status: str
    response_message: Optional[str]
    response_date: Optional[datetime]
    created_at: datetime

class BookingCreate(BaseModel):
    wedding_id: int
    vendor_id: int
    package_id: int
    booking_date: datetime
    guest_count: int

class BookingResponse(BaseModel):
    id: int
    wedding_id: int
    vendor_id: int
    package_id: int
    booking_date: datetime
    guest_count: int
    total_cost: int
    advance_paid: int
    advance_payment_date: Optional[datetime]
    balance_due_date: Optional[datetime]
    balance_paid: int
    balance_payment_date: Optional[datetime]
    status: str
    cancellation_reason: Optional[str]
    created_at: datetime
    updated_at: datetime

class BookingListResponse(BaseModel):
    bookings: List[BookingResponse]
    total_count: int

class ReviewCreate(BaseModel):
    booking_id: int
    rating: int = Field(..., ge=1, le=5)
    review_text: Optional[str]

class ReviewResponse(BaseModel):
    id: int
    booking_id: int
    user_id: int
    vendor_id: int
    rating: int
    review_text: Optional[str]
    created_at: datetime

class WeddingDashboardResponse(BaseModel):
    wedding_id: int
    total_bookings: int
    total_budget: int
    total_spent: int
    pending_payments: int
    days_until_wedding: int
    bookings: List[BookingResponse]
    vendor_contacts: List[dict]  # Simplified vendor contact info
    timeline: List[dict]  # Simplified timeline/checklist

class SubscriptionPlanResponse(BaseModel):
    id: int
    name: str
    plan_type: str  # BASIC, PREMIUM, ELITE
    price: int  # In smallest currency unit (paise/cents)
    billing_cycle: str  # MONTHLY, QUARTERLY, YEARLY
    features: List[str]
    is_popular: bool
    discount_percentage: int

class SubscriptionResponse(BaseModel):
    id: int
    user_id: int
    plan_type: str
    start_date: datetime
    end_date: datetime
    is_active: bool
    auto_renew: bool
    billing_cycle: str
    amount: int
    currency: str
    created_at: datetime
    updated_at: datetime

class PaymentOrderCreate(BaseModel):
    subscription_id: int
    amount: int
    currency: str = "INR"

class PaymentOrderResponse(BaseModel):
    id: int
    user_id: int
    subscription_id: Optional[int]
    order_id: str
    amount: int
    currency: str
    status: str
    created_at: datetime

class PaymentVerifyRequest(BaseModel):
    order_id: str
    payment_id: str
    signature: str

class PaymentVerifyResponse(BaseModel):
    success: bool
    message: str
    subscription_activated: bool

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    subscription_id: Optional[int]
    payment_order_id: Optional[int]
    transaction_id: Optional[str]
    amount: int
    currency: str
    status: str
    payment_method: Optional[str]
    created_at: datetime

class RefundRequest(BaseModel):
    transaction_id: int
    amount: int
    reason: str

class RefundResponse(BaseModel):
    id: int
    user_id: int
    transaction_id: int
    amount: int
    currency: str
    status: str
    reason: str
    refund_id: Optional[str]
    processed_at: Optional[datetime]
    created_at: datetime

class SubscriptionCancelRequest(BaseModel):
    subscription_id: int

class SubscriptionCancelResponse(BaseModel):
    success: bool
    message: str
    auto_renew_disabled: bool

class VendorRegistrationCreate(BaseModel):
    business_name: str = Field(..., max_length=200)
    owner_name: str = Field(..., max_length=100)
    service_category: str = Field(..., max_length=100)
    years_in_business: int = Field(..., ge=0)
    gst_number: Optional[str] = Field(None, max_length=50)
    pan_number: str = Field(..., max_length=20)
    email: str = Field(..., max_length=100)
    phone: str = Field(..., max_length=20)
    alternate_phone: Optional[str] = Field(None, max_length=20)
    website_url: Optional[str] = Field(None, max_length=200)
    social_media_links: Optional[List[str]] = None
    country: str = Field("India", max_length=100)
    state: str = Field(..., max_length=100)
    city: str = Field(..., max_length=100)
    complete_address: str
    pincode: str = Field(..., max_length=10)
    service_areas: Optional[List[str]] = None
    business_registration_certificate: Optional[str] = Field(None, max_length=500)
    gst_certificate: Optional[str] = Field(None, max_length=500)
    id_proof: str = Field(..., max_length=500)
    address_proof: str = Field(..., max_length=500)
    portfolio_photos: Optional[List[str]] = None
    portfolio_videos: Optional[List[str]] = None
    work_samples: Optional[List[str]] = None
    client_testimonials: Optional[List[str]] = None
    subscription_plan: str = Field(..., pattern=r'^(BASIC|PREMIUM|ELITE)$')

class VendorRegistrationResponse(BaseModel):
    id: int
    business_name: str
    owner_name: str
    service_category: str
    years_in_business: int
    gst_number: Optional[str]
    pan_number: str
    email: str
    phone: str
    alternate_phone: Optional[str]
    website_url: Optional[str]
    social_media_links: Optional[List[str]]
    country: str
    state: str
    city: str
    complete_address: str
    pincode: str
    service_areas: Optional[List[str]]
    business_registration_certificate: Optional[str]
    gst_certificate: Optional[str]
    id_proof: str
    address_proof: str
    portfolio_photos: Optional[List[str]]
    portfolio_videos: Optional[List[str]]
    work_samples: Optional[List[str]]
    client_testimonials: Optional[List[str]]
    subscription_plan: str
    payment_status: str
    verification_status: str
    created_at: datetime
    updated_at: datetime

class VendorSubscriptionPlanResponse(BaseModel):
    plan_type: str
    price: int  # In smallest currency unit (paise/cents)
    features: List[str]
    commission_rate: float  # Percentage (e.g., 15.0 for 15%)
    leads_limit: Optional[int]  # None for unlimited

class VendorSubscriptionResponse(BaseModel):
    id: int
    vendor_id: int
    plan_type: str
    start_date: datetime
    end_date: datetime
    is_active: bool
    auto_renew: bool
    billing_cycle: str
    amount: int
    currency: str
    status: str
    created_at: datetime
    updated_at: datetime

# Enhanced QuoteRequestCreate and QuoteRequestResponse
class QuoteCreate(BaseModel):
    quote_request_id: int
    vendor_id: int
    valid_until: datetime
    package_name: str = Field(..., max_length=200)
    package_description: Optional[str] = None
    breakdown: dict  # Cost breakdown as dictionary
    subtotal: int  # In smallest currency unit (paise/cents)
    tax_amount: int  # In smallest currency unit (paise/cents)
    total_amount: int  # In smallest currency unit (paise/cents)
    payment_terms: dict  # Payment terms as dictionary
    inclusions: List[str]
    exclusions: List[str]
    terms_conditions: str
    cancellation_policy: str
    vendor_contact: str = Field(..., max_length=200)

class QuoteResponse(BaseModel):
    id: int
    quote_request_id: int
    vendor_id: int
    quote_number: str
    valid_until: datetime
    package_name: str
    package_description: Optional[str]
    breakdown: dict
    subtotal: int
    tax_amount: int
    total_amount: int
    payment_terms: dict
    inclusions: List[str]
    exclusions: List[str]
    terms_conditions: str
    cancellation_policy: str
    vendor_contact: str
    status: str
    created_at: datetime
    updated_at: datetime

class VendorDashboardMetrics(BaseModel):
    total_leads_received: int
    quotes_sent: int
    bookings_confirmed: int
    revenue_this_month: int
    platform_commission: int
    vendor_earnings: int
    pending_bookings: int
    completed_services: int
    average_rating: float
    profile_views: int

class VendorDashboardResponse(BaseModel):
    metrics: VendorDashboardMetrics
    recent_leads: List[QuoteRequestResponse]
    recent_bookings: List[BookingResponse]
    recent_reviews: List[ReviewResponse]

class VendorListFilter(BaseModel):
    category: Optional[str] = None
    city: Optional[str] = None
    cuisine_type: Optional[List[str]] = None
    service_type: Optional[str] = None
    dietary: Optional[List[str]] = None
    price_range_min: Optional[int] = None
    price_range_max: Optional[int] = None
    rating: Optional[int] = None
    availability_date: Optional[datetime] = None
    sort_by: Optional[str] = None  # rating, price, popularity

class VendorPackageCreate(BaseModel):
    name: str = Field(..., max_length=200)
    description: Optional[str] = None
    price: int  # In smallest currency unit (paise/cents)
    guest_count_min: Optional[int] = None
    guest_count_max: Optional[int] = None
    included_services: List[str]
    duration: Optional[str] = Field(None, max_length=50)

class VendorPackageUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    price: Optional[int] = None
    guest_count_min: Optional[int] = None
    guest_count_max: Optional[int] = None
    included_services: Optional[List[str]] = None
    duration: Optional[str] = Field(None, max_length=50)
