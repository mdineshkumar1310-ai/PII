from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app import schemas, crud, models
from app.database import get_db
from app.auth import get_current_user

router = APIRouter(prefix="/logs", tags=["Scan Logs & Metrics"])


@router.get("", response_model=List[schemas.ScanLogResponse])
def get_history(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Retrieves the complete scan log history for the authenticated user.
    """
    return crud.get_scan_logs(db=db, user_id=current_user.id, skip=skip, limit=limit)


@router.get("/summary", response_model=schemas.ScanSummaryResponse)
def get_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Aggregates metrics and statistics (totals, type breakdowns) for dashboard displays.
    """
    summary_data = crud.get_scan_summary(db=db, user_id=current_user.id)
    return summary_data


@router.get("/{scan_log_id}", response_model=schemas.ScanLogResponse)
def get_log_detail(
    scan_log_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Returns full metadata and bounding-box entries for a specific scan.
    """
    scan_log = crud.get_scan_log(db=db, scan_log_id=scan_log_id)
    if not scan_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan record not found"
        )
        
    # Ensure users can only access their own scan logs
    if scan_log.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view this scan log."
        )
        
    return scan_log
