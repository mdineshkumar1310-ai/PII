from sqlalchemy.orm import Session
from sqlalchemy import func
from app import models, schemas
from app.auth import get_password_hash
from typing import Optional, List, Dict

# --- User Actions ---
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()

def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()

def create_user(db: Session, user: schemas.UserCreate):
    hashed_pwd = get_password_hash(user.password)
    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pwd
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# --- Scan Actions ---
def create_scan_log(
    db: Session, 
    filename: str, 
    file_type: str, 
    file_size: int, 
    user_id: Optional[int] = None
) -> models.ScanLog:
    db_log = models.ScanLog(
        user_id=user_id,
        filename=filename,
        file_type=file_type,
        file_size=file_size,
        status="Pending",
        pii_count=0
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def update_scan_log(db: Session, scan_log_id: int, status: str, pii_count: int) -> models.ScanLog:
    db_log = db.query(models.ScanLog).filter(models.ScanLog.id == scan_log_id).first()
    if db_log:
        db_log.status = status
        db_log.pii_count = pii_count
        db.commit()
        db.refresh(db_log)
    return db_log

def create_pii_entity(
    db: Session, 
    scan_log_id: int, 
    entity: schemas.PiiEntityCreate
) -> models.PiiEntity:
    db_entity = models.PiiEntity(
        scan_log_id=scan_log_id,
        entity_type=entity.entity_type,
        entity_value=entity.entity_value,
        start_char=entity.start_char,
        end_char=entity.end_char,
        confidence=entity.confidence
    )
    db.add(db_entity)
    db.commit()
    db.refresh(db_entity)
    return db_entity


# --- Retrieve Actions ---
def get_scan_logs(db: Session, user_id: Optional[int] = None, skip: int = 0, limit: int = 100) -> List[models.ScanLog]:
    query = db.query(models.ScanLog)
    if user_id is not None:
        query = query.filter(models.ScanLog.user_id == user_id)
    return query.order_by(models.ScanLog.scanned_at.desc()).offset(skip).limit(limit).all()

def get_scan_log(db: Session, scan_log_id: int) -> Optional[models.ScanLog]:
    return db.query(models.ScanLog).filter(models.ScanLog.id == scan_log_id).first()

def get_scan_summary(db: Session, user_id: Optional[int] = None) -> Dict:
    # Build filter condition
    filter_cond = True
    if user_id is not None:
        filter_cond = models.ScanLog.user_id == user_id

    # Total Scans Completed
    total_scanned = db.query(func.count(models.ScanLog.id))\
        .filter(filter_cond)\
        .filter(models.ScanLog.status == "Completed")\
        .scalar() or 0

    # Total PII Detected
    total_pii = db.query(func.sum(models.ScanLog.pii_count))\
        .filter(filter_cond)\
        .scalar() or 0

    # PII By Type
    pii_types_query = db.query(
        models.PiiEntity.entity_type, 
        func.count(models.PiiEntity.id)
    ).join(models.ScanLog).filter(filter_cond).group_by(models.PiiEntity.entity_type).all()
    
    pii_by_type = {item[0]: item[1] for item in pii_types_query}

    # Recent Scans
    recent_scans = db.query(models.ScanLog)\
        .filter(filter_cond)\
        .order_by(models.ScanLog.scanned_at.desc())\
        .limit(5)\
        .all()

    return {
        "total_scanned": total_scanned,
        "total_pii": total_pii,
        "pii_by_type": pii_by_type,
        "recent_scans": recent_scans
    }
