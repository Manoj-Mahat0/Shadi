from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.database import get_db
from app.services.security_service import (
    validate_message_content, log_security_violation, get_user_violations,
    determine_action_for_violation, apply_violation_action, validate_password_strength,
    report_fraud, get_user_audit_logs
)
from app.schemas.security import (
    MessageValidationRequest, MessageValidationResponse, ViolationListResponse,
    FraudReportRequest, FraudReportResponse, AuditLogResponse, PasswordValidationRequest,
    PasswordValidationResponse
)

router = APIRouter()

@router.post("/chats/{chat_id}/messages/validate", response_model=MessageValidationResponse)
def validate_message(
    chat_id: int,
    validation_request: MessageValidationRequest,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Pre-validate message content for security violations
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        # Validate message content
        is_valid, violations = validate_message_content(validation_request.message_content)
        
        action_required = None
        if not is_valid:
            # Log the violation
            violation_type = violations[0] if violations else "UNKNOWN"
            log_security_violation(
                db,
                user_id,
                chat_id,
                validation_request.message_content,
                violation_type,
                ", ".join(violations),
                "MESSAGE_BLOCKED"
            )
            
            # Determine appropriate action
            action_required = determine_action_for_violation(db, user_id)
            
            # Apply the action if needed
            if action_required != "WARNING" and action_required != "WARNING_STRICT":
                apply_violation_action(db, user_id, action_required)
        
        return MessageValidationResponse(
            is_valid=is_valid,
            violations=violations,
            action_required=action_required
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to validate message"
        )

@router.get("/security/violations", response_model=ViolationListResponse)
def get_violations(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get security violations for the current user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = get_user_violations(db, user_id, page, page_size)
        
        return ViolationListResponse(
            violations=result["violations"],
            total_count=result["total_count"],
            page=result["page"],
            page_size=result["page_size"],
            has_next=result["has_next"],
            has_previous=result["has_previous"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve violations"
        )

@router.post("/security/report-fraud", response_model=FraudReportResponse)
def report_fraud_endpoint(
    report_request: FraudReportRequest,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Report fraudulent activity
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        reporter_user_id = 1  # Replace with current_user.id when auth is implemented
        
        report = report_fraud(
            db,
            reporter_user_id,
            report_request.reported_user_id,
            report_request.reason,
            report_request.details
        )
        
        return FraudReportResponse(
            id=report.id,
            reporter_user_id=report.reporter_user_id,
            reported_user_id=report.reported_user_id,
            reason=report.reason,
            details=report.details,
            status=report.status,
            created_at=report.created_at,
            resolved_at=report.resolved_at
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit fraud report"
        )

@router.post("/security/validate-password", response_model=PasswordValidationResponse)
def validate_password(
    validation_request: PasswordValidationRequest,
    db: Session = Depends(get_db)
):
    """
    Validate password strength
    """
    try:
        is_valid, requirements = validate_password_strength(validation_request.password)
        
        return PasswordValidationResponse(
            is_valid=is_valid,
            requirements=requirements
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to validate password"
        )

@router.get("/security/audit-logs", response_model=List[AuditLogResponse])
def get_audit_logs(
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db),
    # current_user = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get audit logs for the current user
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = get_user_audit_logs(db, user_id, page, page_size)
        
        return result["logs"]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve audit logs"
        )