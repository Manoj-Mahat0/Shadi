from fastapi import APIRouter, Depends, HTTPException, status, Header
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.middleware.jwt_middleware import get_current_user_from_token

router = APIRouter()

@router.get("/test")
def test_endpoint():
    """
    Test endpoint to confirm vendor API is working
    """
    return {"message": "Vendor API is working"}

@router.get("/subscription-plans")
def get_subscription_plans():
    """
    Get all available vendor subscription plans
    """
    plans = [
        {
            "plan_type": "BASIC",
            "price": 299900,  # ₹2,999 in paise
            "features": [
                "Profile listing on platform",
                "Up to 15 leads/month",
                "Basic analytics",
                "Email support",
                "Standard listing placement"
            ],
            "commission_rate": 15.0,  # 15%
            "leads_limit": 15
        },
        {
            "plan_type": "PREMIUM",
            "price": 599900,  # ₹5,999 in paise
            "features": [
                "All Basic features",
                "Unlimited leads",
                "Priority listing (top 10)",
                "Featured badge",
                "Advanced analytics",
                "Phone + chat support",
                "Custom package creation",
                "Review management tools"
            ],
            "commission_rate": 12.0,  # 12%
            "leads_limit": None  # Unlimited
        },
        {
            "plan_type": "ELITE",
            "price": 999900,  # ₹9,999 in paise
            "features": [
                "All Premium features",
                "Homepage featured placement",
                "Exclusive 'Elite Vendor' badge",
                "Dedicated account manager",
                "Marketing support (social media posts)",
                "Priority customer support (24/7)",
                "Multiple branches listing",
                "Special promotions & discounts"
            ],
            "commission_rate": 10.0,  # 10%
            "leads_limit": None  # Unlimited
        }
    ]
    return plans

# Protected endpoint - requires JWT authentication
@router.get("/dashboard")
def get_vendor_dashboard(authorization: str = Header(None)):
    """
    Get vendor dashboard (protected endpoint)
    Requires valid JWT token in Authorization header
    """
    current_user = get_current_user_from_token(authorization)
    
    # In a real implementation, this would return actual dashboard data
    return {
        "message": f"Welcome to your vendor dashboard, {current_user.full_name}",
        "user_id": current_user.id,
        "email": current_user.email
    }