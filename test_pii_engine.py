import pytest
import os
import sys

# Ensure backend directory is in python search path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.detector import validate_verhoeff, validate_luhn, detector_engine

def test_verhoeff_validator():
    """
    Test Verhoeff Aadhaar checksum logic.
    """
    # Valid Aadhaar numbers (using Verhoeff checksum)
    assert validate_verhoeff("3623 9821 3435") == True
    assert validate_verhoeff("5489 8456 2254") == True
    assert validate_verhoeff("548984562254") == True

    # Invalid numbers (incorrect checksum or length)
    assert validate_verhoeff("3623 9821 3430") == False
    assert validate_verhoeff("123456789012") == False  # Invalid start digit (starts with 1)
    assert validate_verhoeff("54898456225") == False   # Too short


def test_luhn_validator():
    """
    Test Luhn Credit Card checksum logic.
    """
    # Valid credit card numbers (pass Luhn)
    assert validate_luhn("49927398716") == True
    assert validate_luhn("4388576018402626") == True

    # Invalid credit card numbers
    assert validate_luhn("49927398717") == False
    assert validate_luhn("123456789012") == False


def test_pii_detector_aadhaar():
    """
    Assert that the PiiDetector tags valid Aadhaar numbers.
    """
    text = "The applicant's Aadhaar number is 5489 8456 2254. Please store this securely."
    results = detector_engine.scan_text(text)
    
    assert len(results) == 1
    assert results[0]["entity_type"] == "AADHAAR"
    assert results[0]["entity_value"] == "5489 8456 2254"


def test_pii_detector_pan():
    """
    Assert that the PiiDetector flags PAN card numbers.
    """
    text = "Kindly note my Permanent Account Number (PAN) is ABCDE1234F."
    results = detector_engine.scan_text(text)
    
    assert len(results) == 1
    assert results[0]["entity_type"] == "PAN"
    assert results[0]["entity_value"] == "ABCDE1234F"


def test_pii_detector_upi():
    """
    Assert that the PiiDetector flags UPI addresses.
    """
    text = "Send the hackathon deposit to sih2026@sbi or user.name@paytm."
    results = detector_engine.scan_text(text)
    
    assert len(results) == 2
    types = [r["entity_type"] for r in results]
    values = [r["entity_value"] for r in results]
    
    assert "UPI_ID" in types
    assert "sih2026@sbi" in values
    assert "user.name@paytm" in values


def test_pii_detector_ifsc():
    """
    Assert that the PiiDetector flags banking IFSC codes.
    """
    text = "Branch bank code is SBIN0001234."
    results = detector_engine.scan_text(text)
    
    assert len(results) == 1
    assert results[0]["entity_type"] == "IFSC"
    assert results[0]["entity_value"] == "SBIN0001234"


def test_pii_detector_email_phone():
    """
    Assert that standard email and telephone contacts are flagged.
    """
    text = "Reach out at contact@hackathon.sih.gov.in or call +91 9876543210."
    results = detector_engine.scan_text(text)
    
    types = [r["entity_type"] for r in results]
    assert "EMAIL_ADDRESS" in types
    assert "PHONE_NUMBER" in types
