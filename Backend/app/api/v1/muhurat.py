from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.services.muhurat_service import (
    get_auspicious_dates, create_wedding_record, book_astrologer_consultation,
    confirm_muhurat_date, change_muhurat_date, get_wedding_details,
    get_astrologer_consultations
)
from app.schemas.discovery import (
    MuhuratCalendarRequest, CalendarDateResponse, AstrologerConsultationRequest,
    AstrologerConsultationResponse, ConfirmMuhuratRequest, ConfirmMuhuratResponse,
    ChangeMuhuratRequest, ChangeMuhuratResponse, WeddingResponse
)

router = APIRouter()

@router.get("/muhurat/calendar", response_model=List[CalendarDateResponse])
def get_muhurat_calendar(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    month: Optional[int] = None,
    year: Optional[int] = None,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get auspicious dates from the Hindu calendar
    """
    try:
        # Parse date strings to datetime objects
        parsed_start_date = None
        parsed_end_date = None
        
        if start_date:
            parsed_start_date = datetime.fromisoformat(start_date)
        
        if end_date:
            parsed_end_date = datetime.fromisoformat(end_date)
        
        # Get auspicious dates
        dates = get_auspicious_dates(
            db,
            parsed_start_date,
            parsed_end_date,
            month,
            year
        )
        
        return dates
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve auspicious dates"
        )

@router.post("/muhurat/astrologer-consultation", response_model=AstrologerConsultationResponse)
def book_astrologer_endpoint(
    consultation_data: AstrologerConsultationRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Book an astrologer consultation for muhurat selection
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        consultation = book_astrologer_consultation(
            db,
            user_id,
            consultation_data.wedding_id,
            consultation_data.groom_dob,
            consultation_data.groom_time_of_birth,
            consultation_data.groom_place_of_birth,
            consultation_data.bride_dob,
            consultation_data.bride_time_of_birth,
            consultation_data.bride_place_of_birth,
            consultation_data.questions
        )
        
        return consultation
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to book astrologer consultation"
        )

@router.post("/muhurat/confirm", response_model=ConfirmMuhuratResponse)
def confirm_muhurat_endpoint(
    confirm_data: ConfirmMuhuratRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Confirm the muhurat date for a wedding
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = confirm_muhurat_date(
            db,
            user_id,
            confirm_data.wedding_id,
            confirm_data.muhurat_date,
            confirm_data.muhurat_location
        )
        
        return ConfirmMuhuratResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to confirm muhurat date"
        )

@router.put("/muhurat/{wedding_id}/change", response_model=ChangeMuhuratResponse)
def change_muhurat_endpoint(
    wedding_id: int,
    change_data: ChangeMuhuratRequest,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Change the muhurat date for a wedding
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        result = change_muhurat_date(
            db,
            user_id,
            wedding_id,
            change_data.new_date,
            change_data.new_location,
            change_data.reason
        )
        
        return ChangeMuhuratResponse(**result)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to change muhurat date"
        )

@router.get("/muhurat/wedding/{wedding_id}", response_model=WeddingResponse)
def get_wedding_endpoint(
    wedding_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get wedding details
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        wedding = get_wedding_details(
            db,
            wedding_id,
            user_id
        )
        
        return wedding
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve wedding details"
        )

@router.get("/muhurat/{wedding_id}/consultations", response_model=List[AstrologerConsultationResponse])
def get_consultations_endpoint(
    wedding_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Get all astrologer consultations for a wedding
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        consultations = get_astrologer_consultations(
            db,
            wedding_id,
            user_id
        )
        
        return consultations
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve astrologer consultations"
        )

@router.post("/muhurat/wedding", response_model=WeddingResponse)
def create_wedding_endpoint(
    match_id: int,
    db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user)  # Uncomment when auth is implemented
):
    """
    Create a wedding record for a match
    """
    try:
        # For now, we'll use a hardcoded user_id for testing
        user_id = 1  # Replace with current_user.id when auth is implemented
        
        wedding = create_wedding_record(
            db,
            match_id,
            user_id
        )
        
        return wedding
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create wedding record"
        )