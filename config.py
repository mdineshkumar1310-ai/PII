import os
from pathlib import Path

# Base Directory of the Project
BASE_DIR = Path(__file__).resolve().parent.parent

class Settings:
    PROJECT_NAME: str = "Government PII Detector"
    PROJECT_VERSION: str = "1.0.0"

    # Database Settings
    # Default to PostgreSQL, but fallback is handled gracefully in database.py
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@localhost:5432/pii_detector"
    )
    
    # JWT Auth Settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "sih_hackathon_super_secret_key_2026_antigravity")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # OCR Settings
    # Windows default path is typically C:\Program Files\Tesseract-OCR\tesseract.exe
    TESSERACT_CMD: str = os.getenv(
        "TESSERACT_CMD",
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )

    # Storage Settings
    UPLOAD_DIR: Path = BASE_DIR / "uploads"
    REDACTED_DIR: Path = BASE_DIR / "redacted"
    REPORTS_DIR: Path = BASE_DIR / "reports"

    def __init__(self):
        # Create storage directories if they do not exist
        self.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        self.REDACTED_DIR.mkdir(parents=True, exist_ok=True)
        self.REPORTS_DIR.mkdir(parents=True, exist_ok=True)

settings = Settings()
