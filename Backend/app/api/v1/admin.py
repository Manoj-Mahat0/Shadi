from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.services.admin_service import (
    admin_login, get_dashboard_stats, get_users, suspend_user,
    activate_user, delete_user, get_reports, resolve_report,
    get_analytics_data, get_audit_logs
)
from app.schemas.admin import (
    AdminLoginRequest, AdminLoginResponse, DashboardStatsResponse,
    UserListPaginationResponse, UserActionRequest, UserActionResponse,
    ReportListPaginationResponse, ReportActionRequest, ReportActionResponse,
    AnalyticsDataResponse, AuditLogPaginationResponse
)

router = APIRouter()

@router.post("/admin/auth/login", response_model=AdminLoginResponse)
def admin_login_endpoint(
    login_data: AdminLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Admin login with email and password
    """
    try:
        result = admin_login(db, login_data.email, login_data.password)
        if not result or not result["is_authenticated"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        admin = result["admin"]
        
        # In a real implementation, we would generate a JWT token
        # For now, we'll return a mock token
        access_token = "mock_admin_token"
        
        return AdminLoginResponse(
            access_token=access_token,
            token_type="bearer",
            admin_id=admin.id,
            full_name=admin.full_name,
            is_super_admin=admin.is_super_admin
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to login"
        )

@router.get("/admin/dashboard/stats", response_model=DashboardStatsResponse)
def get_dashboard_stats_endpoint(
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Get dashboard statistics
    """
    try:
        stats = get_dashboard_stats(db)
        return DashboardStatsResponse(**stats)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve dashboard stats"
        )

@router.get("/admin/users", response_model=UserListPaginationResponse)
def get_users_endpoint(
    status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Get all users with filtering and pagination
    """
    try:
        result = get_users(db, status, search, page, page_size)
        
        return UserListPaginationResponse(
            users=result["users"],
            total_count=result["total_count"],
            page=result["page"],
            page_size=result["page_size"],
            has_next=result["has_next"],
            has_previous=result["has_previous"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve users"
        )

@router.put("/admin/users/{user_id}/suspend", response_model=UserActionResponse)
def suspend_user_endpoint(
    user_id: int,
    action_data: UserActionRequest,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Suspend a user
    """
    try:
        if action_data.action != "suspend":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid action"
            )
        
        result = suspend_user(
            db,
            user_id,
            action_data.duration_days,
            action_data.reason
        )
        
        return UserActionResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to suspend user"
        )

@router.put("/admin/users/{user_id}/activate", response_model=UserActionResponse)
def activate_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Activate a suspended user
    """
    try:
        result = activate_user(db, user_id)
        return UserActionResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to activate user"
        )

@router.delete("/admin/users/{user_id}", response_model=UserActionResponse)
def delete_user_endpoint(
    user_id: int,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Delete a user
    """
    try:
        result = delete_user(db, user_id)
        return UserActionResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete user"
        )

@router.get("/admin/reports", response_model=ReportListPaginationResponse)
def get_reports_endpoint(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Get all reports with filtering and pagination
    """
    try:
        # Parse date strings to datetime objects
        parsed_start_date = None
        parsed_end_date = None
        
        if start_date:
            parsed_start_date = datetime.fromisoformat(start_date)
        
        if end_date:
            parsed_end_date = datetime.fromisoformat(end_date)
        
        result = get_reports(
            db,
            status,
            priority,
            parsed_start_date,
            parsed_end_date,
            page,
            page_size
        )
        
        return ReportListPaginationResponse(
            reports=result["reports"],
            total_count=result["total_count"],
            page=result["page"],
            page_size=result["page_size"],
            has_next=result["has_next"],
            has_previous=result["has_previous"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve reports"
        )

@router.put("/admin/reports/{report_id}/resolve", response_model=ReportActionResponse)
def resolve_report_endpoint(
    report_id: int,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Resolve a report
    """
    try:
        result = resolve_report(db, report_id)
        return ReportActionResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to resolve report"
        )

@router.get("/admin/analytics", response_model=AnalyticsDataResponse)
def get_analytics_endpoint(
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Get analytics data
    """
    try:
        data = get_analytics_data(db)
        return AnalyticsDataResponse(**data)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve analytics data"
        )

@router.get("/admin/audit-logs", response_model=AuditLogPaginationResponse)
def get_audit_logs_endpoint(
    user_id: Optional[int] = None,
    action: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    page: int = 1,
    page_size: int = 50,
    db: Session = Depends(get_db)
    # current_admin = Depends(get_current_admin)  # Uncomment when auth is implemented
):
    """
    Get audit logs with filtering and pagination
    """
    try:
        # Parse date strings to datetime objects
        parsed_start_date = None
        parsed_end_date = None
        
        if start_date:
            parsed_start_date = datetime.fromisoformat(start_date)
        
        if end_date:
            parsed_end_date = datetime.fromisoformat(end_date)
        
        result = get_audit_logs(
            db,
            user_id,
            action,
            parsed_start_date,
            parsed_end_date,
            page,
            page_size
        )
        
        return AuditLogPaginationResponse(
            logs=result["logs"],
            total_count=result["total_count"],
            page=result["page"],
            page_size=result["page_size"],
            has_next=result["has_next"],
            has_previous=result["has_previous"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve audit logs"
        )