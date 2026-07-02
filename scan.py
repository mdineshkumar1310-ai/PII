import os
import shutil
import uuid
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app import schemas, crud, models
from app.database import get_db
from app.auth import get_current_user_optional
from app.config import settings
from app.core.extractor import extract_text_from_file
from app.core.detector import detector_engine
from app.core.redactor import redact_file
from app.core.reporter import generate_pdf_report

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/scan", tags=["Scanning & Redaction"])


@router.post("/upload")
def scan_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: Optional[models.User] = Depends(get_current_user_optional)
):
    """
    Uploads a file, extracts text, scans for PII, stores findings in DB,
    and returns scan details along with extracted text and found entities.
    """
    user_id = current_user.id if current_user else None
    
    # Generate unique filename for storage to avoid duplicates
    file_uuid = uuid.uuid4().hex
    file_ext = os.path.splitext(file.filename)[1]
    saved_filename = f"{file_uuid}{file_ext}"
    saved_path = settings.UPLOAD_DIR / saved_filename

    # 1. Save uploaded file to disk
    try:
        with saved_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Failed to write file to disk: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded file."
        )

    # Get file size
    file_size = saved_path.stat().st_size

    # 2. Create database log entry (Pending status)
    scan_log = crud.create_scan_log(
        db=db,
        filename=file.filename,
        file_type=file_ext,
        file_size=file_size,
        user_id=user_id
    )

    try:
        # 3. Extract text from file (triggers OCR if image or scanned PDF)
        extracted_text = extract_text_from_file(str(saved_path))
        
        # 4. Scan extracted text for PII
        pii_entities = detector_engine.scan_text(extracted_text)

        # 5. Save PII Entities in database
        saved_entities = []
        for entity in pii_entities:
            entity_data = schemas.PiiEntityCreate(
                entity_type=entity["entity_type"],
                entity_value=entity["entity_value"],
                start_char=entity["start_char"],
                end_char=entity["end_char"],
                confidence=entity["confidence"]
            )
            saved_entity = crud.create_pii_entity(
                db=db,
                scan_log_id=scan_log.id,
                entity=entity_data
            )
            saved_entities.append(saved_entity)

        # 6. Mark scan log as Completed and update count
        crud.update_scan_log(
            db=db,
            scan_log_id=scan_log.id,
            status="Completed",
            pii_count=len(pii_entities)
        )

        return {
            "scan_id": scan_log.id,
            "filename": scan_log.filename,
            "file_type": scan_log.file_type,
            "file_size": scan_log.file_size,
            "pii_count": len(pii_entities),
            "status": "Completed",
            "scanned_at": scan_log.scanned_at,
            "extracted_text": extracted_text,
            # Serialize entities in response
            "entities": [
                {
                    "entity_type": e.entity_type,
                    "entity_value": e.entity_value,
                    "start_char": e.start_char,
                    "end_char": e.end_char,
                    "confidence": e.confidence
                } for e in saved_entities
            ]
        }

    except Exception as e:
        logger.error(f"Error during scan pipeline: {e}")
        # Mark log as Failed in DB
        crud.update_scan_log(
            db=db,
            scan_log_id=scan_log.id,
            status="Failed",
            pii_count=0
        )
        # Clean up file on failure if desired
        if saved_path.exists():
            os.remove(saved_path)
            
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Scanning failed: {str(e)}"
        )


@router.post("/{scan_log_id}/redact", response_model=schemas.RedactResponse)
def redact_scan_file(
    scan_log_id: int,
    request: schemas.RedactRequest,
    db: Session = Depends(get_db)
):
    """
    Loads a scan log, applies text masking to the original file,
    and returns download information for the redacted file.
    """
    scan_log = crud.get_scan_log(db=db, scan_log_id=scan_log_id)
    if not scan_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan record not found"
        )
        
    if scan_log.status != "Completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot redact a file that has not been successfully scanned."
        )

    # Locate uploaded file
    # We find it by matching size & ext to find the file uuid in settings.UPLOAD_DIR
    original_file = None
    for file in os.listdir(settings.UPLOAD_DIR):
        file_path = settings.UPLOAD_DIR / file
        if file_path.stat().st_size == scan_log.file_size and file_path.suffix == scan_log.file_type:
            original_file = file_path
            break

    if not original_file or not original_file.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Original uploaded file has been purged from server cache."
        )

    # Configure output file name
    redacted_filename = f"redacted_{scan_log.id}_{original_file.name}"
    # If original was image, output will be a .txt file containing redacted OCR text
    if original_file.suffix.lower() in [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"]:
        redacted_filename += ".txt"
        
    redacted_path = settings.REDACTED_DIR / redacted_filename

    # Build entity dict list from models
    entities_list = [
        {
            "entity_type": e.entity_type,
            "entity_value": e.entity_value,
            "start_char": e.start_char,
            "end_char": e.end_char
        } for e in scan_log.entities
    ]

    try:
        # Execute redaction engine
        redact_file(
            file_path=str(original_file),
            entities=entities_list,
            output_path=str(redacted_path),
            redact_char=request.redaction_char,
            redact_all=request.redact_all,
            selected_types=request.selected_types
        )
        
        # Calculate how many PII elements were redacted
        redacted_count = len(entities_list)
        if request.selected_types:
            redacted_count = len([e for e in entities_list if e["entity_type"] in request.selected_types])

        return schemas.RedactResponse(
            message="Document redacted successfully.",
            redacted_filename=scan_log.filename.replace(scan_log.file_type, f"_redacted{scan_log.file_type}"),
            redacted_file_url=f"/api/scan/download/{redacted_filename}",
            pii_redacted_count=redacted_count
        )

    except Exception as e:
        logger.error(f"Redaction process failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Redaction failed: {str(e)}"
        )


@router.get("/download/{filename}")
def download_redacted_file(filename: str):
    """
    Downloads a redacted document file.
    """
    file_path = settings.REDACTED_DIR / filename
    if not file_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Requested file does not exist or has expired."
        )
        
    # Return as attachment with standard download prompts
    original_display_name = filename.split("_", 2)[-1] if "_" in filename else filename
    return FileResponse(
        path=file_path, 
        filename=original_display_name,
        media_type="application/octet-stream"
    )


@router.get("/{scan_log_id}/report")
def export_scan_report(
    scan_log_id: int,
    db: Session = Depends(get_db)
):
    """
    Generates and downloads the PDF Compliance Scan Summary Report.
    """
    scan_log = crud.get_scan_log(db=db, scan_log_id=scan_log_id)
    if not scan_log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scan record not found"
        )

    report_filename = f"report_{scan_log.id}.pdf"
    report_path = settings.REPORTS_DIR / report_filename

    try:
        generate_pdf_report(scan_log, str(report_path))
        return FileResponse(
            path=report_path,
            filename=f"PII_Scan_Report_{scan_log.filename}.pdf",
            media_type="application/pdf"
        )
    except Exception as e:
        logger.error(f"Report export failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not generate report: {str(e)}"
        )
