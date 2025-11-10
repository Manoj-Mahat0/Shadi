from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base

class Like(Base):
    __tablename__ = "likes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    liked_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    liked_user = relationship("User", foreign_keys=[liked_user_id])

class Match(Base):
    __tablename__ = "matches"
    
    id = Column(Integer, primary_key=True, index=True)
    user1_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    user2_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user1 = relationship("User", foreign_keys=[user1_id])
    user2 = relationship("User", foreign_keys=[user2_id])
    chat = relationship("Chat", back_populates="match", uselist=False)

class Block(Base):
    __tablename__ = "blocks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    blocked_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String(200))  # Optional reason for blocking
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    blocked_user = relationship("User", foreign_keys=[blocked_user_id])

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    reporter_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reported_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason = Column(String(50))  # Category of report (Inappropriate, Spam, Fake, etc.)
    details = Column(Text)  # Additional details about the report
    status = Column(String(20), default="PENDING")  # PENDING, RESOLVED, DISMISSED
    created_at = Column(DateTime, server_default=func.now())
    resolved_at = Column(DateTime, nullable=True)
    
    # Relationships
    reporter = relationship("User", foreign_keys=[reporter_user_id])
    reported = relationship("User", foreign_keys=[reported_user_id])

class Skip(Base):
    __tablename__ = "skips"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    skipped_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    expires_at = Column(DateTime, nullable=True)  # When the skip expires (30 days)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User", foreign_keys=[user_id])
    skipped_user = relationship("User", foreign_keys=[skipped_user_id])

class Meeting(Base):
    __tablename__ = "meetings"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    requester_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    responder_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    meeting_number = Column(Integer, default=1)  # 1st, 2nd, 3rd meeting, etc.
    proposed_date = Column(DateTime, nullable=False)
    proposed_time = Column(String(20), nullable=False)  # Store as string HH:MM
    location = Column(String(200), nullable=False)  # Meeting location
    message = Column(Text)  # Optional message from requester
    status = Column(String(20), default="PENDING")  # PENDING, ACCEPTED, REJECTED, SCHEDULED, CANCELLED, COMPLETED
    response_message = Column(Text)  # Optional message from responder
    counter_proposal_date = Column(DateTime, nullable=True)  # For rescheduling
    counter_proposal_time = Column(String(20), nullable=True)
    counter_proposal_location = Column(String(200), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    match = relationship("Match")
    requester = relationship("User", foreign_keys=[requester_user_id])
    responder = relationship("User", foreign_keys=[responder_user_id])

class CalendarEvent(Base):
    __tablename__ = "calendar_events"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    event_title = Column(String(200), nullable=False)
    event_description = Column(Text)
    start_datetime = Column(DateTime, nullable=False)
    end_datetime = Column(DateTime, nullable=False)
    location = Column(String(200))
    reminder_times = Column(Text)  # JSON string of reminder times
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    meeting = relationship("Meeting", backref="calendar_event")

class MeetingFeedback(Base):
    __tablename__ = "meeting_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    meeting_id = Column(Integer, ForeignKey("meetings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    rating = Column(Integer)  # 1-5 stars
    decision = Column(String(20))  # INTERESTED, NOT_INTERESTED
    comments = Column(Text)  # Optional feedback
    red_flags = Column(Text)  # Optional issues
    submitted_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    meeting = relationship("Meeting", backref="feedback")
    user = relationship("User")

class FamilyInquiry(Base):
    __tablename__ = "family_inquiries"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    initiator_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    family_background = Column(Text)  # Family background & values
    financial_expectations = Column(Text)  # Financial expectations (NO DOWRY)
    living_arrangements = Column(Text)  # Living arrangements post-marriage
    career_plans = Column(Text)  # Career plans after marriage
    children_planning = Column(Text)  # Children planning timeline
    religious_practices = Column(Text)  # Religious practices level
    special_requirements = Column(Text)  # Special requirements
    status = Column(String(20), default="PENDING")  # PENDING, APPROVED, REJECTED, NEEDS_CHANGES
    revision_count = Column(Integer, default=0)  # Track revision rounds
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    match = relationship("Match")
    initiator = relationship("User", foreign_keys=[initiator_user_id])

class InquiryRevision(Base):
    __tablename__ = "inquiry_revisions"
    
    id = Column(Integer, primary_key=True, index=True)
    family_inquiry_id = Column(Integer, ForeignKey("family_inquiries.id"), nullable=False)
    reviser_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    changes_suggested = Column(Text)  # Changes suggested
    comments = Column(Text)  # Comments on specific points
    revision_number = Column(Integer)  # Revision round number
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    family_inquiry = relationship("FamilyInquiry", backref="revisions")
    reviser = relationship("User")

class FamilyMeeting(Base):
    __tablename__ = "family_meetings"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    proposed_date = Column(DateTime, nullable=False)
    venue_type = Column(String(50))  # Hotel/Banquet/Home
    dietary_preferences = Column(String(50))  # Veg/Non-Veg/Mixed
    special_requirements = Column(Text)
    status = Column(String(20), default="PENDING")  # PENDING, CONFIRMED, COMPLETED, CANCELLED
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    match = relationship("Match")

class FamilyMeetingAttendee(Base):
    __tablename__ = "family_meeting_attendees"
    
    id = Column(Integer, primary_key=True, index=True)
    family_meeting_id = Column(Integer, ForeignKey("family_meetings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    full_name = Column(String(100), nullable=False)
    relation = Column(String(100), nullable=False)  # Relation to user (Father, Mother, etc.)
    family_side = Column(String(20))  # BRIDE or GROOM
    is_confirmed = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    meeting = relationship("FamilyMeeting", backref="attendees")
    user = relationship("User")

class Subscription(Base):
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan_type = Column(String(50))  # PREMIUM, ELITE, etc.
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User")

class Booking(Base):
    __tablename__ = "bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    family_meeting_id = Column(Integer, ForeignKey("family_meetings.id"), nullable=False)
    venue_name = Column(String(200), nullable=False)
    booking_date = Column(DateTime, nullable=False)
    total_cost = Column(Integer)  # In smallest currency unit (paise/cents)
    deposit_paid = Column(Integer)  # In smallest currency unit (paise/cents)
    status = Column(String(20), default="PENDING")  # PENDING, CONFIRMED, CANCELLED
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    meeting = relationship("FamilyMeeting", backref="booking")

class Wedding(Base):
    __tablename__ = "weddings"
    
    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"), nullable=False)
    muhurat_date = Column(DateTime)
    muhurat_location = Column(String(200))
    is_confirmed = Column(Boolean, default=False)
    confirmation_date = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    match = relationship("Match")

class MuhuratConsultation(Base):
    __tablename__ = "muhurat_consultations"
    
    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("weddings.id"), nullable=False)
    groom_dob = Column(DateTime, nullable=False)
    groom_time_of_birth = Column(String(20))
    groom_place_of_birth = Column(String(100))
    bride_dob = Column(DateTime, nullable=False)
    bride_time_of_birth = Column(String(20))
    bride_place_of_birth = Column(String(100))
    questions = Column(Text)  # Specific questions/concerns
    consultation_date = Column(DateTime)
    astrologer_id = Column(Integer)  # Reference to astrologer
    status = Column(String(20), default="PENDING")  # PENDING, BOOKED, COMPLETED
    cost = Column(Integer)  # In smallest currency unit (paise/cents)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    wedding = relationship("Wedding", backref="consultations")

class CalendarDate(Base):
    __tablename__ = "calendar_dates"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, unique=True)
    auspiciousness_score = Column(Integer)  # 0-100
    nakshatra = Column(String(50))
    tithi = Column(String(50))
    is_auspicious = Column(Boolean, default=True)
    inauspicious_periods = Column(Text)  # Kharmas, etc.
    recommendations = Column(Text)  # Recommended for what purposes
    created_at = Column(DateTime, server_default=func.now())

class Vendor(Base):
    __tablename__ = "vendors"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)  # Marriage Halls, Catering, Photography, etc.
    location = Column(String(200))
    city = Column(String(100))
    area = Column(String(100))
    capacity_min = Column(Integer)
    capacity_max = Column(Integer)
    rating = Column(Integer)  # 1-5 stars
    review_count = Column(Integer, default=0)
    photo_gallery = Column(Text)  # JSON string of photo URLs
    virtual_tour_url = Column(String(500))
    description = Column(Text)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

class VendorPackage(Base):
    __tablename__ = "vendor_packages"
    
    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    name = Column(String(200), nullable=False)
    description = Column(Text)
    price = Column(Integer)  # In smallest currency unit (paise/cents)
    guest_count_min = Column(Integer)
    guest_count_max = Column(Integer)
    included_services = Column(Text)  # JSON string of included services
    duration = Column(String(50))  # e.g., "Full Day", "Half Day"
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    vendor = relationship("Vendor", backref="packages")

class VendorBooking(Base):
    __tablename__ = "vendor_bookings"
    
    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("weddings.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    package_id = Column(Integer, ForeignKey("vendor_packages.id"), nullable=False)
    booking_date = Column(DateTime, nullable=False)
    guest_count = Column(Integer)
    total_cost = Column(Integer)  # In smallest currency unit (paise/cents)
    advance_paid = Column(Integer)  # 25% of total
    advance_payment_date = Column(DateTime)
    balance_due_date = Column(DateTime)
    balance_paid = Column(Integer, default=0)
    balance_payment_date = Column(DateTime)
    status = Column(String(20), default="PENDING")  # PENDING, CONFIRMED, COMPLETED, CANCELLED
    cancellation_reason = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    wedding = relationship("Wedding", backref="vendor_bookings")
    vendor = relationship("Vendor")
    package = relationship("VendorPackage")

class VendorChat(Base):
    __tablename__ = "vendor_chats"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    message = Column(Text, nullable=False)
    is_from_user = Column(Boolean, default=True)  # True if from user, False if from vendor
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    booking = relationship("Booking", backref="chats")
    user = relationship("User")
    vendor = relationship("Vendor")

class Quote(Base):
    __tablename__ = "quotes"
    
    id = Column(Integer, primary_key=True, index=True)
    quote_request_id = Column(Integer, ForeignKey("quote_requests.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    quote_number = Column(String(50), unique=True, nullable=False)  # QT-2024-001234
    valid_until = Column(DateTime, nullable=False)
    package_name = Column(String(200))
    package_description = Column(Text)
    breakdown = Column(Text)  # JSON string of cost breakdown
    subtotal = Column(Integer)  # In smallest currency unit (paise/cents)
    tax_amount = Column(Integer)  # In smallest currency unit (paise/cents)
    total_amount = Column(Integer)  # In smallest currency unit (paise/cents)
    payment_terms = Column(Text)  # JSON string of payment terms
    inclusions = Column(Text)  # JSON string of inclusions
    exclusions = Column(Text)  # JSON string of exclusions
    terms_conditions = Column(Text)
    cancellation_policy = Column(Text)
    vendor_contact = Column(String(200))
    status = Column(String(20), default="SENT")  # SENT, ACCEPTED, REJECTED, NEGOTIATION, EXPIRED
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    quote_request = relationship("QuoteRequest", backref="quotes")
    vendor = relationship("Vendor")

class QuoteRequest(Base):
    __tablename__ = "quote_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    wedding_id = Column(Integer, ForeignKey("weddings.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    guest_count = Column(Integer)
    meal_type = Column(String(100))
    cuisine_preferences = Column(Text)  # JSON string of cuisine preferences
    dietary = Column(Text)  # JSON string of dietary requirements
    special_requirements = Column(Text)
    budget_range_min = Column(Integer)  # In smallest currency unit (paise/cents)
    budget_range_max = Column(Integer)  # In smallest currency unit (paise/cents)
    timeline = Column(String(100))
    status = Column(String(20), default="PENDING")  # PENDING, RESPONDED, ACCEPTED, REJECTED
    response_message = Column(Text)
    response_date = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    wedding = relationship("Wedding", backref="quote_requests")
    vendor = relationship("Vendor")

class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    rating = Column(Integer)  # 1-5 stars
    review_text = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    booking = relationship("Booking", backref="reviews")
    user = relationship("User")
    vendor = relationship("Vendor")

class UserSubscription(Base):
    __tablename__ = "user_subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan_type = Column(String(20), nullable=False)  # BASIC, PREMIUM, ELITE
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)
    auto_renew = Column(Boolean, default=False)
    billing_cycle = Column(String(20))  # MONTHLY, QUARTERLY, YEARLY
    amount = Column(Integer)  # In smallest currency unit (paise/cents)
    currency = Column(String(3), default="INR")
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User", backref="user_subscriptions")

class VendorSubscription(Base):
    __tablename__ = "vendor_subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    vendor_id = Column(Integer, ForeignKey("vendors.id"), nullable=False)
    plan_type = Column(String(20), nullable=False)  # BASIC, PREMIUM, ELITE
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=False)  # Starts as inactive until verified
    auto_renew = Column(Boolean, default=False)
    billing_cycle = Column(String(20))  # MONTHLY, QUARTERLY, YEARLY
    amount = Column(Integer)  # In smallest currency unit (paise/cents)
    currency = Column(String(3), default="INR")
    status = Column(String(20), default="PENDING")  # PENDING, ACTIVE, EXPIRED, CANCELLED
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    vendor = relationship("Vendor", backref="subscriptions")

class VendorRegistration(Base):
    __tablename__ = "vendor_registrations"
    
    id = Column(Integer, primary_key=True, index=True)
    business_name = Column(String(200), nullable=False)
    owner_name = Column(String(100), nullable=False)
    service_category = Column(String(100), nullable=False)
    years_in_business = Column(Integer, nullable=False)
    gst_number = Column(String(50))
    pan_number = Column(String(20), nullable=False)
    email = Column(String(100), nullable=False)
    phone = Column(String(20), nullable=False)
    alternate_phone = Column(String(20))
    website_url = Column(String(200))
    social_media_links = Column(Text)  # JSON string of social media links
    country = Column(String(100), default="India")
    state = Column(String(100), nullable=False)
    city = Column(String(100), nullable=False)
    complete_address = Column(Text, nullable=False)
    pincode = Column(String(10), nullable=False)
    service_areas = Column(Text)  # JSON string of service areas (cities)
    business_registration_certificate = Column(String(500))  # File path/URL
    gst_certificate = Column(String(500))  # File path/URL
    id_proof = Column(String(500))  # File path/URL
    address_proof = Column(String(500))  # File path/URL
    portfolio_photos = Column(Text)  # JSON string of photo URLs
    portfolio_videos = Column(Text)  # JSON string of video URLs
    work_samples = Column(Text)  # JSON string of work samples
    client_testimonials = Column(Text)  # JSON string of testimonials
    subscription_plan = Column(String(20))  # BASIC, PREMIUM, ELITE
    payment_status = Column(String(20), default="PENDING")  # PENDING, PAID, VERIFIED, REJECTED
    verification_status = Column(String(20), default="PENDING")  # PENDING, APPROVED, REQUEST_MORE_INFO, REJECTED
    admin_notes = Column(Text)  # Notes from admin during verification
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    # Will be linked to Vendor after approval

class PaymentOrder(Base):
    __tablename__ = "payment_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"))
    order_id = Column(String(100), unique=True, nullable=False)  # Razorpay order_id
    amount = Column(Integer, nullable=False)  # In smallest currency unit (paise/cents)
    currency = Column(String(3), default="INR")
    status = Column(String(20), default="PENDING")  # PENDING, PAID, FAILED, REFUNDED
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User")
    subscription = relationship("Subscription", backref="payment_orders")

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id"))
    payment_order_id = Column(Integer, ForeignKey("payment_orders.id"))
    transaction_id = Column(String(100), unique=True)  # Razorpay payment_id
    amount = Column(Integer, nullable=False)  # In smallest currency unit (paise/cents)
    currency = Column(String(3), default="INR")
    status = Column(String(20), default="PENDING")  # PENDING, SUCCESS, FAILED, REFUNDED
    payment_method = Column(String(50))  # UPI, CARD, NETBANKING, WALLET
    gateway_response = Column(Text)  # JSON response from payment gateway
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User")
    subscription = relationship("Subscription")
    payment_order = relationship("PaymentOrder", backref="transactions")

class Refund(Base):
    __tablename__ = "refunds"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    transaction_id = Column(Integer, ForeignKey("transactions.id"), nullable=False)
    amount = Column(Integer, nullable=False)  # In smallest currency unit (paise/cents)
    currency = Column(String(3), default="INR")
    status = Column(String(20), default="PENDING")  # PENDING, APPROVED, REJECTED, PROCESSED
    reason = Column(Text)
    refund_id = Column(String(100))  # Razorpay refund_id
    processed_at = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    user = relationship("User")
    transaction = relationship("Transaction", backref="refunds")