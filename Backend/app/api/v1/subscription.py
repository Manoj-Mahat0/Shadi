from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.services.subscription_service import (
    get_subscription_plans, get_user_subscription, create_payment_order,
    verify_payment, create_subscription, request_refund, get_user_transactions,
    cancel_auto_renewal, check_subscription_feature_access
)
from app.schemas.discovery import (
    SubscriptionPlanResponse, SubscriptionResponse, PaymentOrderCreate,
    PaymentOrderResponse, PaymentVerifyRequest, PaymentVerifyResponse,
    TransactionResponse, RefundRequest, RefundResponse,
    SubscriptionCancelRequest, SubscriptionCancelResponse
)

router = APIRouter()

@router.get("/subscriptions/plans", response_model=List[SubscriptionPlanResponse])
def get_subscription_plans_endpoint():
    """
    Get all available subscription plans
    """
    try:
        plans = get_subscription_plans()
        return plans
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve subscription plans"
        )

@router.get("/subscriptions/my-subscription", response_model=Optional[SubscriptionResponse])
def get_my_subscription_endpoint(
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get current active subscription for the user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        subscription = get_user_subscription(db, user_id)
        return subscription
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve subscription"
        )

@router.post("/payments/create-order", response_model=PaymentOrderResponse)
def create_payment_order_endpoint(
    order_data: PaymentOrderCreate,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Create a payment order for Razorpay
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        payment_order = create_payment_order(
            db,
            user_id,
            order_data.subscription_id,
            order_data.amount,
            order_data.currency
        )
        
        return payment_order
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment order"
        )

@router.post("/payments/verify", response_model=PaymentVerifyResponse)
def verify_payment_endpoint(
    verify_data: PaymentVerifyRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Verify payment with Razorpay signature
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = verify_payment(
            db,
            user_id,
            verify_data.order_id,
            verify_data.payment_id,
            verify_data.signature
        )
        
        return PaymentVerifyResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify payment"
        )

@router.post("/subscriptions", response_model=SubscriptionResponse)
def create_subscription_endpoint(
    plan_type: str,
    billing_cycle: str,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Create a subscription for the user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        subscription = create_subscription(
            db,
            user_id,
            plan_type,
            billing_cycle
        )
        
        return subscription
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create subscription"
        )

@router.post("/payments/refund", response_model=RefundResponse)
def request_refund_endpoint(
    refund_data: RefundRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Request a refund for a transaction
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        refund = request_refund(
            db,
            user_id,
            refund_data.transaction_id,
            refund_data.amount,
            refund_data.reason
        )
        
        return refund
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to request refund"
        )

@router.get("/payments/transactions", response_model=List[TransactionResponse])
def get_transactions_endpoint(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get payment history for the user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = get_user_transactions(
            db,
            user_id,
            page,
            page_size
        )
        
        return result["transactions"]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve transactions"
        )

@router.post("/subscriptions/cancel", response_model=SubscriptionCancelResponse)
def cancel_subscription_endpoint(
    cancel_data: SubscriptionCancelRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Cancel auto-renewal for a subscription
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = cancel_auto_renewal(
            db,
            user_id,
            cancel_data.subscription_id
        )
        
        return SubscriptionCancelResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to cancel subscription"
        )

@router.get("/subscriptions/check-feature/{feature}")
def check_feature_access_endpoint(
    feature: str,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Check if user has access to a specific feature
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        has_access = check_subscription_feature_access(db, user_id, feature)
        
        return {
            "feature": feature,
            "has_access": has_access
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to check feature access"
        )