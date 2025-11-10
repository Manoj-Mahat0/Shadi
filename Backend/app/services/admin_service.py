from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import hashlib
import os
from app.models.user import Admin, User, AuditLog
from app.models.profile import Profile, Photo
from app.models.discovery import Match, Report, Meeting, Wedding, UserSubscription, VendorBooking

def hash_password(password: str) -> str:
    """Hash a password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_admin_password(plain_password: str, hashed_password: str) -> bool:
    """Verify admin password"""
    return hash_password(plain_password) == hashed_password

def admin_login(
    db: Session,
    email: str,
    password: str
) -> Optional[dict]:
    """
    Admin login with email and password
    """
    # Get admin from environment variables for super admin
    super_admin_email = os.getenv("ADMIN_EMAIL", "admin@matrimonial.com")
    super_admin_password = os.getenv("ADMIN_PASSWORD", "admin123")
    
    # Check if it's the super admin
    if email == super_admin_email and password == super_admin_password:
        # Create a temporary admin object
        admin = Admin(
            id=0,
            email=email,
            full_name="Super Admin",
            is_super_admin=True
        )
        
        # Update last login
        admin.last_login = datetime.now()
        # In a real implementation, we would update the database
        
        return {
            "admin": admin,
            "is_authenticated": True
        }
    
    # Check regular admin
    admin = db.query(Admin).filter(Admin.email == email).first()
    if not admin:
        return None
    
    if verify_admin_password(password, admin.password_hash):
        # Update last login
        admin.last_login = datetime.now()
        db.commit()
        
        return {
            "admin": admin,
            "is_authenticated": True
        }
    
    return None

def get_dashboard_stats(db: Session) -> dict:
    """
    Get dashboard statistics
    """
    # User Statistics
    total_users = db.query(User).count()
    new_users_today = db.query(User).filter(
        User.created_at >= datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    ).count()
    
    one_week_ago = datetime.now() - timedelta(days=7)
    new_users_week = db.query(User).filter(User.created_at >= one_week_ago).count()
    
    one_month_ago = datetime.now() - timedelta(days=30)
    new_users_month = db.query(User).filter(User.created_at >= one_month_ago).count()
    
    active_users = db.query(User).filter(User.status == "ACTIVE").count()
    suspended_users = db.query(User).filter(User.status == "SUSPENDED").count()
    deleted_users = db.query(User).filter(User.status == "DELETED").count()
    
    # Profile Statistics
    total_profiles = db.query(Profile).count()
    completed_profiles = db.query(Profile).filter(Profile.completion_percentage >= 80).count()
    incomplete_profiles = total_profiles - completed_profiles
    profile_completion_rate = (completed_profiles / total_profiles * 100) if total_profiles > 0 else 0
    
    # Verification Statistics
    email_verified = db.query(User).filter(User.is_email_verified == True).count()
    phone_verified = db.query(User).filter(User.is_phone_verified == True).count()
    
    # For photo and ID verification, we would need to check the profile table
    # This is a simplified implementation
    photo_verified = 0
    id_verified = 0
    
    # Revenue Statistics (simplified)
    total_revenue = 0
    revenue_this_month = 0
    subscription_revenue = 0
    booking_revenue = 0
    
    # Engagement Metrics
    total_matches = db.query(Match).count()
    active_chats = db.query(Chat).count()
    meetings_scheduled = db.query(Meeting).count()
    weddings_planned = db.query(Wedding).filter(Wedding.is_confirmed == True).count()
    
    return {
        # User Statistics
        "total_users": total_users,
        "new_users_today": new_users_today,
        "new_users_week": new_users_week,
        "new_users_month": new_users_month,
        "active_users": active_users,
        "suspended_users": suspended_users,
        "deleted_users": deleted_users,
        
        # Profile Statistics
        "total_profiles": total_profiles,
        "completed_profiles": completed_profiles,
        "incomplete_profiles": incomplete_profiles,
        "profile_completion_rate": round(profile_completion_rate, 1),
        
        # Verification Statistics
        "email_verified": email_verified,
        "phone_verified": phone_verified,
        "photo_verified": photo_verified,
        "id_verified": id_verified,
        
        # Revenue Statistics
        "total_revenue": total_revenue,
        "revenue_this_month": revenue_this_month,
        "subscription_revenue": subscription_revenue,
        "booking_revenue": booking_revenue,
        
        # Engagement Metrics
        "total_matches": total_matches,
        "active_chats": active_chats,
        "meetings_scheduled": meetings_scheduled,
        "weddings_planned": weddings_planned
    }

def get_users(
    db: Session,
    status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Get all users with filtering and pagination
    """
    query = db.query(User)
    
    # Apply status filter
    if status:
        query = query.filter(User.status == status)
    
    # Apply search filter
    if search:
        search_filter = or_(
            User.full_name.ilike(f"%{search}%"),
            User.email.ilike(f"%{search}%"),
            User.phone.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Order by registration date (newest first)
    query = query.order_by(User.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    users = query.offset(offset).limit(page_size).all()
    
    return {
        "users": users,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(users) < total_count,
        "has_previous": page > 1
    }

def suspend_user(
    db: Session,
    user_id: int,
    duration_days: Optional[int] = None,
    reason: Optional[str] = None
) -> dict:
    """
    Suspend a user
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    
    user.status = "SUSPENDED"
    
    # Log the action
    audit_log = AuditLog(
        user_id=user_id,
        action="USER_SUSPENDED",
        details=f"Suspended for {duration_days} days. Reason: {reason}" if duration_days else f"Suspended indefinitely. Reason: {reason}"
    )
    db.add(audit_log)
    
    db.commit()
    
    return {
        "success": True,
        "message": f"User suspended successfully"
    }

def activate_user(
    db: Session,
    user_id: int
) -> dict:
    """
    Activate a suspended user
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    
    user.status = "ACTIVE"
    
    # Log the action
    audit_log = AuditLog(
        user_id=user_id,
        action="USER_ACTIVATED",
        details="User activated by admin"
    )
    db.add(audit_log)
    
    db.commit()
    
    return {
        "success": True,
        "message": "User activated successfully"
    }

def delete_user(
    db: Session,
    user_id: int
) -> dict:
    """
    Delete a user
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return {
            "success": False,
            "message": "User not found"
        }
    
    user.status = "DELETED"
    
    # Log the action
    audit_log = AuditLog(
        user_id=user_id,
        action="USER_DELETED",
        details="User deleted by admin"
    )
    db.add(audit_log)
    
    db.commit()
    
    return {
        "success": True,
        "message": "User deleted successfully"
    }

def get_reports(
    db: Session,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Get all reports with filtering and pagination
    """
    query = db.query(Report)
    
    # Apply status filter
    if status:
        query = query.filter(Report.status == status)
    
    # Apply priority filter
    if priority:
        query = query.filter(Report.priority == priority)
    
    # Apply date range filter
    if start_date:
        query = query.filter(Report.created_at >= start_date)
    
    if end_date:
        query = query.filter(Report.created_at <= end_date)
    
    # Order by creation date (newest first)
    query = query.order_by(Report.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    reports = query.offset(offset).limit(page_size).all()
    
    return {
        "reports": reports,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(reports) < total_count,
        "has_previous": page > 1
    }

def resolve_report(
    db: Session,
    report_id: int
) -> dict:
    """
    Resolve a report
    """
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        return {
            "success": False,
            "message": "Report not found"
        }
    
    report.status = "RESOLVED"
    report.updated_at = datetime.now()
    
    # Log the action
    audit_log = AuditLog(
        user_id=report.reported_by_user_id,
        action="REPORT_RESOLVED",
        details=f"Report {report_id} resolved by admin"
    )
    db.add(audit_log)
    
    db.commit()
    
    return {
        "success": True,
        "message": "Report resolved successfully"
    }

def get_analytics_data(db: Session) -> dict:
    """
    Get analytics data
    """
    # User Growth Data (simplified - last 30 days)
    user_registrations_last_30_days = []
    profile_completions_last_30_days = []
    
    for i in range(30):
        date = datetime.now() - timedelta(days=i)
        count = db.query(User).filter(
            User.created_at >= date.replace(hour=0, minute=0, second=0, microsecond=0),
            User.created_at < (date + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        ).count()
        
        user_registrations_last_30_days.append({
            "date": date.strftime("%Y-%m-%d"),
            "count": count
        })
    
    # Match Success Rate Data (simplified)
    total_likes = 0  # This would require a likes table
    total_matches = db.query(Match).count()
    total_meetings = db.query(Meeting).count()
    total_weddings = db.query(Wedding).filter(Wedding.is_confirmed == True).count()
    
    likes_to_matches_ratio = (total_matches / total_likes) if total_likes > 0 else 0
    matches_to_meetings_ratio = (total_meetings / total_matches) if total_matches > 0 else 0
    meetings_to_weddings_ratio = (total_weddings / total_meetings) if total_meetings > 0 else 0
    
    # Revenue Data (simplified)
    daily_revenue_last_30_days = []
    subscription_revenue_breakdown = {}
    booking_revenue_breakdown = {}
    
    return {
        "user_registrations_last_30_days": user_registrations_last_30_days,
        "profile_completions_last_30_days": profile_completions_last_30_days,
        "likes_to_matches_ratio": round(likes_to_matches_ratio, 2),
        "matches_to_meetings_ratio": round(matches_to_meetings_ratio, 2),
        "meetings_to_weddings_ratio": round(meetings_to_weddings_ratio, 2),
        "daily_revenue_last_30_days": daily_revenue_last_30_days,
        "subscription_revenue_breakdown": subscription_revenue_breakdown,
        "booking_revenue_breakdown": booking_revenue_breakdown
    }

def get_audit_logs(
    db: Session,
    user_id: Optional[int] = None,
    action: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 50
) -> dict:
    """
    Get audit logs with filtering and pagination
    """
    query = db.query(AuditLog)
    
    # Apply user filter
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)
    
    # Apply action filter
    if action:
        query = query.filter(AuditLog.action == action)
    
    # Apply date range filter
    if start_date:
        query = query.filter(AuditLog.created_at >= start_date)
    
    if end_date:
        query = query.filter(AuditLog.created_at <= end_date)
    
    # Order by creation date (newest first)
    query = query.order_by(AuditLog.created_at.desc())
    
    # Get total count
    total_count = query.count()
    
    # Apply pagination
    offset = (page - 1) * page_size
    logs = query.offset(offset).limit(page_size).all()
    
    return {
        "logs": logs,
        "total_count": total_count,
        "page": page,
        "page_size": page_size,
        "has_next": offset + len(logs) < total_count,
        "has_previous": page > 1
    }