import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base
from app.routers import auth, scan, logs

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQL database tables automatically at startup
    logger.info("Initializing database and models...")
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables initialized successfully.")
    except Exception as e:
        logger.error(f"Database table generation failed: {e}")
    yield
    # Cleanup tasks can be added here if needed
    logger.info("Shutting down PII Detector service...")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Identifying Government-issued PII embedded in files.",
    version=settings.PROJECT_VERSION,
    lifespan=lifespan
)

# CORS Policy configuration
# Allows standard React dev ports (3000, 5173, etc.) to request resources
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For hackathon ease; lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routes with api prefix
app.include_router(auth.router, prefix="/api")
app.include_router(scan.router, prefix="/api")
app.include_router(logs.router, prefix="/api")


@app.get("/api/health")
def health_check():
    """Simple status check route to verify api responsiveness."""
    return {"status": "healthy", "service": settings.PROJECT_NAME, "version": settings.PROJECT_VERSION}
