def get_vendor_subscription_plans():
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

def get_subscription_amount(plan_type: str) -> int:
    """
    Get subscription amount based on plan type
    """
    amounts = {
        "BASIC": 299900,    # ₹2,999 in paise
        "PREMIUM": 599900,  # ₹5,999 in paise
        "ELITE": 999900     # ₹9,999 in paise
    }
    return amounts.get(plan_type, 0)