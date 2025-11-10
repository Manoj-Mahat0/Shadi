from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from app.models.discovery import (
    Wedding, Vendor, VendorPackage, VendorBooking, 
    VendorChat, QuoteRequest, Review, Match, Subscription
)
from app.models.user import User

def check_wedding_services_unlock_condition(
    db: Session,
    wedding_id: int,
    user_id: int
) -> dict:
    """
    Check if wedding services are unlocked for a wedding
    """
    # Get wedding record
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        return {"unlocked": False, "error": "Wedding record not found"}
    
    # Check if user is part of the match
    match = wedding.match
    if match.user1_id != user_id and match.user2_id != user_id:
        return {"unlocked": False, "error": "You are not part of this wedding"}
    
    # Check if muhurat is confirmed
    if not wedding.is_confirmed:
        return {"unlocked": False, "error": "Muhurat must be confirmed before booking services"}
    
    return {"unlocked": True, "wedding": wedding}

def get_vendors(
    db: Session,
    category: Optional[str] = None,
    city: Optional[str] = None,
    area: Optional[str] = None,
    capacity_min: Optional[int] = None,
    capacity_max: Optional[int] = None,
    min_rating: Optional[int] = None,
    max_price: Optional[int] = None,
    wedding_date: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 20
) -> dict:
    """
    Get vendors with filtering options
    """
    query = db.query(Vendor)
    
    # Apply filters
    if category:
        query = query.filter(Vendor.category == category)
    
    if city:
        query = query.filter(Vendor.city == city)
    
    if area:
        query = query.filter(Vendor.area == area)
    
    if capacity_min:
        query = query.filter(Vendor.capacity_max >= capacity_min)
    
    if capacity_max:
        query = query.filter(Vendor.capacity_min <= capacity_max)
    
    if min_rating:
        query = query.filter(Vendor.rating >= min_rating)
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    vendors = query.offset(offset).limit(page_size).all()
    
    return {
        "vendors": vendors,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(vendors) < total_count,
        "has_previous": page > 1
    }

def get_vendor_details(
    db: Session,
    vendor_id: int
) -> Vendor:
    """
    Get detailed information about a vendor
    """
    vendor = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    if not vendor:
        raise ValueError("Vendor not found")
    
    return vendor

def chat_with_vendor(
    db: Session,
    user_id: int,
    booking_id: int,
    message: str
) -> VendorChat:
    """
    Chat with a vendor
    """
    # Get booking
    booking = db.query(VendorBooking).filter(VendorBooking.id == booking_id).first()
    if not booking:
        raise ValueError("Booking not found")
    
    # Check if user is part of the wedding
    wedding = booking.wedding
    if wedding.match.user1_id != user_id and wedding.match.user2_id != user_id:
        raise ValueError("You are not part of this wedding")
    
    # Check message count (20 free messages limit)
    message_count = db.query(VendorChat).filter(VendorChat.booking_id == booking_id).count()
    if message_count >= 20:
        raise ValueError("Free message limit (20) reached. Please proceed with booking for more communication.")
    
    # Create chat message
    chat = VendorChat(
        booking_id=booking_id,
        user_id=user_id,
        vendor_id=booking.vendor_id,
        message=message,
        is_from_user=True
    )
    
    db.add(chat)
    db.commit()
    db.refresh(chat)
    
    return chat

def request_quote(
    db: Session,
    user_id: int,
    wedding_id: int,
    vendor_id: int,
    guest_count: int,
    custom_requirements: Optional[str] = None
) -> QuoteRequest:
    """
    Request a quote from a vendor
    """
    # Check unlock condition
    unlock_result = check_wedding_services_unlock_condition(db, wedding_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Get wedding
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding not found")
    
    # Get vendor
    vendor = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    if not vendor:
        raise ValueError("Vendor not found")
    
    # Create quote request
    quote_request = QuoteRequest(
        wedding_id=wedding_id,
        vendor_id=vendor_id,
        guest_count=guest_count,
        custom_requirements=custom_requirements,
        status="PENDING"
    )
    
    db.add(quote_request)
    db.commit()
    db.refresh(quote_request)
    
    return quote_request

def create_booking(
    db: Session,
    user_id: int,
    wedding_id: int,
    vendor_id: int,
    package_id: int,
    booking_date: datetime,
    guest_count: int
) -> VendorBooking:
    """
    Create a booking with a vendor
    """
    # Check unlock condition
    unlock_result = check_wedding_services_unlock_condition(db, wedding_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Get wedding
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding not found")
    
    # Get vendor and package
    vendor = db.query(Vendor).filter(Vendor.id == vendor_id).first()
    if not vendor:
        raise ValueError("Vendor not found")
    
    package = db.query(VendorPackage).filter(VendorPackage.id == package_id).first()
    if not package:
        raise ValueError("Package not found")
    
    # Calculate costs
    total_cost = package.price
    advance_paid = int(total_cost * 0.25)  # 25% advance
    
    # Calculate balance due date (10 days before wedding)
    balance_due_date = wedding.muhurat_date - timedelta(days=10)
    
    # Check subscription for discounts
    subscription = db.query(Subscription).filter(
        and_(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.end_date > datetime.now()
        )
    ).first()
    
    # Apply discounts
    discount = 0
    if subscription and subscription.plan_type == "ELITE":
        # Elite users: 20% off
        discount = int(total_cost * 0.20)
    else:
        # Check for bundle discount (5+ services)
        booking_count = db.query(VendorBooking).filter(
            VendorBooking.wedding_id == wedding_id
        ).count()
        
        if booking_count >= 5:
            # Bundle booking (5+ services): 10% off
            discount = int(total_cost * 0.10)
        else:
            # Check for early bird discount (>6 months ahead)
            days_until_wedding = (wedding.muhurat_date - datetime.now()).days
            if days_until_wedding > 180:  # 6 months
                # Early bird (>6 months ahead): 5% off
                discount = int(total_cost * 0.05)
    
    # Apply discount
    total_cost -= discount
    advance_paid = int(total_cost * 0.25)
    
    # Create booking
    booking = VendorBooking(
        wedding_id=wedding_id,
        vendor_id=vendor_id,
        package_id=package_id,
        booking_date=booking_date,
        guest_count=guest_count,
        total_cost=total_cost,
        advance_paid=advance_paid,
        advance_payment_date=datetime.now(),
        balance_due_date=balance_due_date,
        status="CONFIRMED"
    )
    
    db.add(booking)
    db.commit()
    db.refresh(booking)
    
    return booking

def get_user_bookings(
    db: Session,
    user_id: int,
    wedding_id: int,
    page: int = 1,
    page_size: int = 20
) -> dict:
    """
    Get all bookings for a user's wedding
    """
    # Check unlock condition
    unlock_result = check_wedding_services_unlock_condition(db, wedding_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Get bookings
    query = db.query(VendorBooking).filter(VendorBooking.wedding_id == wedding_id)
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    bookings = query.offset(offset).limit(page_size).all()
    
    return {
        "bookings": bookings,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(bookings) < total_count,
        "has_previous": page > 1
    }

def pay_balance(
    db: Session,
    user_id: int,
    booking_id: int
) -> dict:
    """
    Pay the balance for a booking
    """
    # Get booking
    booking = db.query(VendorBooking).filter(VendorBooking.id == booking_id).first()
    if not booking:
        raise ValueError("Booking not found")
    
    # Check if user is part of the wedding
    wedding = booking.wedding
    if wedding.match.user1_id != user_id and wedding.match.user2_id != user_id:
        raise ValueError("You are not part of this wedding")
    
    # Check if booking is confirmed
    if booking.status != "CONFIRMED":
        raise ValueError("Booking must be confirmed before paying balance")
    
    # Check if balance is already paid
    if booking.balance_paid > 0:
        raise ValueError("Balance already paid")
    
    # Pay balance
    booking.balance_paid = booking.total_cost - booking.advance_paid
    booking.balance_payment_date = datetime.now()
    booking.status = "COMPLETED"
    
    db.commit()
    db.refresh(booking)
    
    return {
        "message": "Balance paid successfully",
        "success": True
    }

def cancel_booking(
    db: Session,
    user_id: int,
    booking_id: int,
    reason: Optional[str] = None
) -> dict:
    """
    Cancel a booking
    """
    # Get booking
    booking = db.query(VendorBooking).filter(VendorBooking.id == booking_id).first()
    if not booking:
        raise ValueError("Booking not found")
    
    # Check if user is part of the wedding
    wedding = booking.wedding
    if wedding.match.user1_id != user_id and wedding.match.user2_id != user_id:
        raise ValueError("You are not part of this wedding")
    
    # Check cancellation policy
    days_until_service = (booking.booking_date - datetime.now()).days
    
    refund_percentage = 0
    if days_until_service > 90:
        # 90 days: 100% refund
        refund_percentage = 100
    elif 60 <= days_until_service <= 90:
        # 60-90 days: 75% refund
        refund_percentage = 75
    elif 30 <= days_until_service < 60:
        # 30-60 days: 50% refund
        refund_percentage = 50
    else:
        # <30 days: No refund
        refund_percentage = 0
    
    refund_amount = int(booking.total_cost * (refund_percentage / 100))
    
    # Cancel booking
    booking.status = "CANCELLED"
    booking.cancellation_reason = reason
    
    db.commit()
    db.refresh(booking)
    
    return {
        "message": f"Booking cancelled. Refund amount: ₹{refund_amount/100:.2f} ({refund_percentage}% of total)",
        "success": True,
        "refund_amount": refund_amount,
        "refund_percentage": refund_percentage
    }

def submit_review(
    db: Session,
    user_id: int,
    booking_id: int,
    rating: int,
    review_text: Optional[str] = None
) -> Review:
    """
    Submit a review for a vendor
    """
    # Get booking
    booking = db.query(VendorBooking).filter(VendorBooking.id == booking_id).first()
    if not booking:
        raise ValueError("Booking not found")
    
    # Check if user is part of the wedding
    wedding = booking.wedding
    if wedding.match.user1_id != user_id and wedding.match.user2_id != user_id:
        raise ValueError("You are not part of this wedding")
    
    # Check if booking is completed
    if booking.status != "COMPLETED":
        raise ValueError("Review can only be submitted for completed bookings")
    
    # Check if review already exists
    existing_review = db.query(Review).filter(Review.booking_id == booking_id).first()
    if existing_review:
        raise ValueError("Review already submitted for this booking")
    
    # Create review
    review = Review(
        booking_id=booking_id,
        user_id=user_id,
        vendor_id=booking.vendor_id,
        rating=rating,
        review_text=review_text
    )
    
    db.add(review)
    db.commit()
    db.refresh(review)
    
    # Update vendor rating
    vendor = booking.vendor
    vendor.review_count += 1
    # In a real implementation, you would recalculate the average rating
    
    db.commit()
    
    return review

def get_wedding_dashboard(
    db: Session,
    user_id: int,
    wedding_id: int
) -> dict:
    """
    Get wedding dashboard with all bookings and information
    """
    # Check unlock condition
    unlock_result = check_wedding_services_unlock_condition(db, wedding_id, user_id)
    if not unlock_result["unlocked"]:
        raise ValueError(unlock_result["error"])
    
    # Get wedding
    wedding = db.query(Wedding).filter(Wedding.id == wedding_id).first()
    if not wedding:
        raise ValueError("Wedding not found")
    
    # Get all bookings for this wedding
    bookings = db.query(VendorBooking).filter(VendorBooking.wedding_id == wedding_id).all()
    
    # Calculate totals
    total_budget = sum([booking.total_cost for booking in bookings])
    total_spent = sum([booking.advance_paid + booking.balance_paid for booking in bookings])
    pending_payments = sum([booking.total_cost - booking.advance_paid - booking.balance_paid for booking in bookings])
    
    # Calculate days until wedding
    days_until_wedding = (wedding.muhurat_date - datetime.now()).days if wedding.muhurat_date else 0
    
    # Get vendor contacts (simplified)
    vendor_contacts = []
    for booking in bookings:
        vendor_contacts.append({
            "vendor_id": booking.vendor_id,
            "vendor_name": booking.vendor.name,
            "vendor_category": booking.vendor.category,
            "contact_info": "Contact through platform"
        })
    
    # Simplified timeline/checklist
    timeline = [
        {"task": "Book Marriage Hall", "status": "completed" if any(b.vendor.category == "Marriage Halls" for b in bookings) else "pending"},
        {"task": "Book Catering", "status": "completed" if any(b.vendor.category == "Catering" for b in bookings) else "pending"},
        {"task": "Book Photography", "status": "completed" if any(b.vendor.category == "Photography" for b in bookings) else "pending"},
        {"task": "Book Decoration", "status": "completed" if any(b.vendor.category == "Decoration" for b in bookings) else "pending"}
    ]
    
    return {
        "wedding_id": wedding_id,
        "total_bookings": len(bookings),
        "total_budget": total_budget,
        "total_spent": total_spent,
        "pending_payments": pending_payments,
        "days_until_wedding": days_until_wedding,
        "bookings": bookings,
        "vendor_contacts": vendor_contacts,
        "timeline": timeline
    }