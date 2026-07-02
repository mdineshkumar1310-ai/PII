import datetime
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    scans = relationship("ScanLog", back_populates="user", cascade="all, delete-orphan")


class ScanLog(Base):
    __tablename__ = "scan_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    filename = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)  # in bytes
    pii_count = Column(Integer, default=0)
    status = Column(String, default="Pending")  # "Pending", "Completed", "Failed"
    scanned_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="scans")
    entities = relationship("PiiEntity", back_populates="scan", cascade="all, delete-orphan")


class PiiEntity(Base):
    __tablename__ = "pii_entities"

    id = Column(Integer, primary_key=True, index=True)
    scan_log_id = Column(Integer, ForeignKey("scan_logs.id", ondelete="CASCADE"), nullable=False)
    entity_type = Column(String, nullable=False)  # e.g., "AADHAAR", "PAN", "EMAIL"
    entity_value = Column(String, nullable=False)  # Masked or encrypted value (e.g., XXXXXX1234)
    start_char = Column(Integer, nullable=False)
    end_char = Column(Integer, nullable=False)
    confidence = Column(Float, nullable=False)

    # Relationships
    scan = relationship("ScanLog", back_populates="entities")
