import logging
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Choose engine based on availability
db_url = settings.DATABASE_URL
engine = None

# Attempt to connect to PostgreSQL; fallback to SQLite if PostgreSQL fails
if db_url.startswith("postgresql"):
    try:
        # Check if database is connectable, otherwise raise error to trigger fallback
        logger.info(f"Attempting to connect to PostgreSQL at {db_url.split('@')[-1]}")
        engine = create_engine(db_url, connect_args={"connect_timeout": 3})
        # Test connection
        with engine.connect() as conn:
            logger.info("Successfully connected to PostgreSQL database.")
    except Exception as e:
        logger.warning(f"Failed to connect to PostgreSQL: {e}. Falling back to SQLite.")
        engine = None

if engine is None:
    sqlite_url = "sqlite:///./pii_detector.db"
    logger.info(f"Using SQLite database at {sqlite_url}")
    engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """
    FastAPI dependency to yield a database session.
    Ensures that the connection is closed after the request completes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
