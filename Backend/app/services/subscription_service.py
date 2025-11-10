from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import List, Optional
from datetime import datetime, timedelta
from app.models.discovery import (
    UserSubscription, PaymentOrder, Transaction, Refund
)
from app.models.user import User

# Subscription plan definitions
SUBSCRIPTION_PLANS = {
    "BASIC": {
        "name": "Basic",
        "price_monthly": 99900,  # ₹999 in paise
        "features": [
            "Unlimited chat",
            "50 likes/day",
            "Basic filters",
            "Email support"
        ]
    },
    "PREMIUM": {
        "name": "Premium",
        "price_monthly": 199900,  # ₹1,999 in paise
        "features": [
            "All Basic features",
            "Unlimited likes",
            "Advanced filters",
            "See who liked you",
            "Family meeting access (REQUIRED)",
            "Rewind last swipe (5/day)",
            "Priority support"
        ]
    },
    "ELITE": {
        "name": "Elite",
        "price_monthly": 499900,  # ₹4,999 in paise
        "features": [
            "All Premium features",
            "Verified profile badge",
            "3x profile visibility",
            "Dedicated relationship manager",
            "Free astrologer consultation",
            "20% discount on wedding services",
            "VIP support"
        ]
    }
}

def get_subscription_plans() -> List[dict]:
    """
    Get all available subscription plans
    """
    plans = []
    
    # BASIC Plan
    plans.append({
        "id": 1,
        "name": SUBSCRIPTION_PLANS["BASIC"]["name"],
        "plan_type": "BASIC",
        "price": SUBSCRIPTION_PLANS["BASIC"]["price_monthly"],
        "billing_cycle": "MONTHLY",
        "features": SUBSCRIPTION_PLANS["BASIC"]["features"],
        "is_popular": False,
        "discount_percentage": 0
    })
    
    # PREMIUM Plan (Most Popular)
    plans.append({
        "id": 2,
        "name": SUBSCRIPTION_PLANS["PREMIUM"]["name"],
        "plan_type": "PREMIUM",
        "price": SUBSCRIPTION_PLANS["PREMIUM"]["price_monthly"],
        "billing_cycle": "MONTHLY",
        "features": SUBSCRIPTION_PLANS["PREMIUM"]["features"],
        "is_popular": True,
        "discount_percentage": 0
    })
    
    # ELITE Plan (Best Value)
    plans.append({
        "id": 3,
        "name": SUBSCRIPTION_PLANS["ELITE"]["name"],
        "plan_type": "ELITE",
        "price": SUBSCRIPTION_PLANS["ELITE"]["price_monthly"],
        "billing_cycle": "MONTHLY",
        "features": SUBSCRIPTION_PLANS["ELITE"]["features"],
        "is_popular": False,
        "discount_percentage": 0
    })
    
    # Quarterly plans with 5% discount
    for plan in plans:
        quarterly_plan = plan.copy()
        quarterly_plan["id"] = plan["id"] + 10  # Different ID
        quarterly_plan["billing_cycle"] = "QUARTERLY"
        quarterly_plan["price"] = int(plan["price"] * 3 * 0.95)  # 3 months with 5% discount
        quarterly_plan["discount_percentage"] = 5
        plans.append(quarterly_plan)
    
    # Yearly plans with 20% discount
    for plan in plans[:3]:  # Only original plans, not quarterly ones
        yearly_plan = plan.copy()
        yearly_plan["id"] = plan["id"] + 20  # Different ID
        yearly_plan["billing_cycle"] = "YEARLY"
        yearly_plan["price"] = int(plan["price"] * 12 * 0.80)  # 12 months with 20% discount
        yearly_plan["discount_percentage"] = 20
        plans.append(yearly_plan)
    
    return plans

def get_user_subscription(
    db: Session,
    user_id: int
) -> Optional[UserSubscription]:
    """
    Get current active subscription for a user
    """
    subscription = db.query(UserSubscription).filter(
        and_(
            UserSubscription.user_id == user_id,
            UserSubscription.is_active == True,
            UserSubscription.end_date > datetime.now()
        )
    ).first()
    
    return subscription

def create_payment_order(
    db: Session,
    user_id: int,
    subscription_id: int,
    amount: int,
    currency: str = "INR"
) -> PaymentOrder:
    """
    Create a payment order for Razorpay
    """
    # In a real implementation, this would call the Razorpay API to create an order
    # For now, we'll generate a mock order ID
    import uuid
    order_id = f"order_{uuid.uuid4().hex[:10]}"
    
    # Create payment order record
    payment_order = PaymentOrder(
        user_id=user_id,
        subscription_id=subscription_id,
        order_id=order_id,
        amount=amount,
        currency=currency,
        status="PENDING"
    )
    
    db.add(payment_order)
    db.commit()
    db.refresh(payment_order)
    
    return payment_order

def verify_payment(
    db: Session,
    user_id: int,
    order_id: str,
    payment_id: str,
    signature: str
) -> dict:
    """
    Verify payment with Razorpay signature
    """
    # Get payment order
    payment_order = db.query(PaymentOrder).filter(
        and_(
            PaymentOrder.order_id == order_id,
            PaymentOrder.user_id == user_id
        )
    ).first()
    
    if not payment_order:
        return {
            "success": False,
            "message": "Payment order not found",
            "subscription_activated": False
        }
    
    # In a real implementation, we would verify the Razorpay signature
    # For now, we'll assume the payment is successful
    
    # Create transaction record
    transaction = Transaction(
        user_id=user_id,
        subscription_id=payment_order.subscription_id,
        payment_order_id=payment_order.id,
        transaction_id=payment_id,
        amount=payment_order.amount,
        currency=payment_order.currency,
        status="SUCCESS",
        payment_method="RAZORPAY"  # This would be determined from the payment response
    )
    
    db.add(transaction)
    
    # Update payment order status
    payment_order.status = "PAID"
    
    # Activate subscription if it exists
    subscription_activated = False
    if payment_order.subscription_id:
        subscription = db.query(UserSubscription).filter(UserSubscription.id == payment_order.subscription_id).first()
        if subscription:
            subscription.is_active = True
            subscription_activated = True
    
    db.commit()
    
    return {
        "success": True,
        "message": "Payment verified successfully",
        "subscription_activated": subscription_activated
    }

def create_subscription(
    db: Session,
    user_id: int,
    plan_type: str,
    billing_cycle: str
) -> UserSubscription:
    """
    Create a subscription for a user
    """
    # Get plan details
    plan = SUBSCRIPTION_PLANS.get(plan_type)
    if not plan:
        raise ValueError("Invalid plan type")
    
    # Calculate amount based on billing cycle
    base_price = plan["price_monthly"]
    if billing_cycle == "QUARTERLY":
        amount = int(base_price * 3 * 0.95)  # 3 months with 5% discount
        duration_days = 90
    elif billing_cycle == "YEARLY":
        amount = int(base_price * 12 * 0.80)  # 12 months with 20% discount
        duration_days = 365
    else:  # MONTHLY
        amount = base_price
        duration_days = 30
    
    # Calculate start and end dates
    start_date = datetime.now()
    end_date = start_date + timedelta(days=duration_days)
    
    # Create subscription
    subscription = UserSubscription(
        user_id=user_id,
        plan_type=plan_type,
        start_date=start_date,
        end_date=end_date,
        is_active=False,  # Will be activated after payment
        auto_renew=False,  # OFF by default as per business rules
        billing_cycle=billing_cycle,
        amount=amount,
        currency="INR"
    )
    
    db.add(subscription)
    db.commit()
    db.refresh(subscription)
    
    return subscription

def request_refund(
    db: Session,
    user_id: int,
    transaction_id: int,
    amount: int,
    reason: str
) -> Refund:
    """
    Request a refund for a transaction
    """
    # Get transaction
    transaction = db.query(Transaction).filter(
        and_(
            Transaction.id == transaction_id,
            Transaction.user_id == user_id
        )
    ).first()
    
    if not transaction:
        raise ValueError("Transaction not found")
    
    # Check if transaction is eligible for refund (within 24 hours)
    time_since_payment = datetime.now() - transaction.created_at
    if time_since_payment > timedelta(hours=24):
        raise ValueError("Refund request must be within 24 hours of payment")
    
    # Check if transaction was successful
    if transaction.status != "SUCCESS":
        raise ValueError("Only successful transactions can be refunded")
    
    # Check if amount is valid
    if amount > transaction.amount:
        raise ValueError("Refund amount cannot exceed transaction amount")
    
    # Create refund request
    refund = Refund(
        user_id=user_id,
        transaction_id=transaction_id,
        amount=amount,
        currency=transaction.currency,
        status="PENDING",
        reason=reason
    )
    
    db.add(refund)
    db.commit()
    db.refresh(refund)
    
    return refund

def get_user_transactions(
    db: Session,
    user_id: int,
    page: int = 1,
    page_size: int = 20
) -> dict:
    """
    Get payment history for a user
    """
    query = db.query(Transaction).filter(Transaction.user_id == user_id)
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    transactions = query.offset(offset).limit(page_size).all()
    
    return {
        "transactions": transactions,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(transactions) < total_count,
        "has_previous": page > 1
    }

def cancel_auto_renewal(
    db: Session,
    user_id: int,
    subscription_id: int
) -> dict:
    """
    Cancel auto-renewal for a subscription
    """
    # Get subscription
    subscription = db.query(UserSubscription).filter(
        and_(
            UserSubscription.id == subscription_id,
            UserSubscription.user_id == user_id
        )
    ).first()
    
    if not subscription:
        return {
            "success": False,
            "message": "Subscription not found",
            "auto_renew_disabled": False
        }
    
    # Disable auto-renewal
    subscription.auto_renew = False
    
    db.commit()
    
    return {
        "success": True,
        "message": "Auto-renewal has been disabled",
        "auto_renew_disabled": True
    }

def check_subscription_feature_access(
    db: Session,
    user_id: int,
    feature: str
) -> bool:
    """
    Check if user has access to a specific feature based on their subscription
    """
    subscription = get_user_subscription(db, user_id)
    
    if not subscription:
        # No active subscription, check if it's a free feature
        if feature in ["limited_likes", "basic_filters"]:
            return True
        return False
    
    # Check feature access based on plan type
    if subscription.plan_type == "BASIC":
        basic_features = [
            "unlimited_chat",
            "limited_likes",  # 50 likes/day
            "basic_filters",
            "email_support"
        ]
        return feature in basic_features
    
    elif subscription.plan_type == "PREMIUM":
        premium_features = [
            "unlimited_chat",
            "unlimited_likes",
            "advanced_filters",
            "see_who_liked",
            "family_meeting_access",
            "rewind_swipe",
            "priority_support"
        ]
        return feature in premium_features
    
    elif subscription.plan_type == "ELITE":
        elite_features = [
            "unlimited_chat",
            "unlimited_likes",
            "advanced_filters",
            "see_who_liked",
            "family_meeting_access",
            "rewind_swipe",
            "priority_support",
            "verified_badge",
            "profile_visibility",
            "dedicated_manager",
            "free_astrologer",
            "wedding_discount",
            "vip_support"
        ]
        return feature in elite_features
    
    return False