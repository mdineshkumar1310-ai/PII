import re
import logging
from typing import List, Dict, Any, Optional
from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern, RecognizerResult, EntityRecognizer
from presidio_analyzer.nlp_engine import SpacyNlpEngine
import spacy

logger = logging.getLogger(__name__)

# Ensure spacy model is downloaded
try:
    spacy.load("en_core_web_sm")
except OSError:
    logger.info("spaCy model 'en_core_web_sm' not found. Downloading...")
    import spacy.cli
    spacy.cli.download("en_core_web_sm")

# --- Validation Algorithms ---

def validate_verhoeff(num_str: str) -> bool:
    """Validate Aadhaar using the Verhoeff Checksum Algorithm."""
    d = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
        [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
        [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
        [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
        [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
        [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
        [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
        [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
        [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
    ]
    p = [
        [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
        [1, 5, 7, 6, 2, 8, 3, 0, 9, 4],
        [5, 8, 0, 3, 7, 9, 6, 1, 4, 2],
        [8, 9, 1, 6, 0, 4, 3, 5, 2, 7],
        [9, 4, 5, 3, 1, 2, 6, 8, 7, 0],
        [4, 2, 8, 6, 5, 7, 3, 9, 0, 1],
        [2, 7, 9, 3, 8, 0, 6, 4, 1, 5],
        [7, 0, 4, 6, 9, 1, 3, 2, 5, 8]
    ]
    
    # Strip spaces or hyphens
    num = "".join(filter(str.isdigit, num_str))
    if len(num) != 12:
        return False
        
    c = 0
    for i, digit in enumerate(reversed(num)):
        c = d[c][p[i % 8][int(digit)]]
    return c == 0


def validate_luhn(card_number_str: str) -> bool:
    """Validate Credit/Debit Card using Luhn Checksum Algorithm."""
    num = "".join(filter(str.isdigit, card_number_str))
    if not (13 <= len(num) <= 19):
        return False
    
    total = 0
    reverse_digits = num[::-1]
    for i, digit in enumerate(reverse_digits):
        val = int(digit)
        if i % 2 == 1:
            val *= 2
            if val > 9:
                val -= 9
        total += val
    return total % 10 == 0


def validate_gstin(gstin_str: str) -> bool:
    """Validate GSTIN format."""
    # Basic check: length 15
    cleaned = "".join(gstin_str.split()).upper()
    if len(cleaned) != 15:
        return False
    # State code validation (01-38 is standard, plus some others)
    state_code = cleaned[:2]
    if not state_code.isdigit():
        return False
    # Next 10 chars is PAN
    pan = cleaned[2:12]
    if not re.match(r"[A-Z]{5}[0-9]{4}[A-Z]", pan):
        return False
    return True


# --- Custom Presidio Recognizers ---

class AadhaarRecognizer(PatternRecognizer):
    """Recognizer for Indian Aadhaar Cards using regex and Verhoeff validation."""
    
    PATTERNS = [
        Pattern(
            name="aadhaar_pattern",
            regex=r"\b[2-9]\d{3}[-\s]?\d{4}[-\s]?\d{4}\b",
            score=0.85
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="AADHAAR",
            patterns=self.PATTERNS,
            context=["aadhaar", "uid", "uidai", "aadhar", "card"]
        )

    def validate_result(self, pattern_text: str) -> bool:
        return validate_verhoeff(pattern_text)


class PanRecognizer(PatternRecognizer):
    """Recognizer for Indian PAN cards using standard alphanumeric patterns."""
    
    PATTERNS = [
        Pattern(
            name="pan_pattern",
            regex=r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
            score=0.85
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="PAN",
            patterns=self.PATTERNS,
            context=["pan", "pancard", "tax", "income tax", "permanent account number"]
        )


class PassportRecognizer(PatternRecognizer):
    """Recognizer for Indian Passport Numbers."""
    
    PATTERNS = [
        Pattern(
            name="passport_pattern",
            regex=r"\b[A-Z]{1}[0-9]{7}\b",
            score=0.8
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="PASSPORT",
            patterns=self.PATTERNS,
            context=["passport", "passport no", "passport number", "travel document"]
        )


class DrivingLicenseRecognizer(PatternRecognizer):
    """Recognizer for Indian Driving Licenses."""
    
    PATTERNS = [
        Pattern(
            name="dl_pattern",
            regex=r"\b[A-Z]{2}[-\s]?[0-9]{2}[-\s]?[0-9]{11}\b|\b[A-Z]{2}[0-9]{13}\b",
            score=0.8
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="DRIVING_LICENSE",
            patterns=self.PATTERNS,
            context=["license", "dl", "driving license", "licence", "driving licence"]
        )


class VoterIdRecognizer(PatternRecognizer):
    """Recognizer for Indian Voter IDs (EPIC Numbers)."""
    
    PATTERNS = [
        Pattern(
            name="voter_pattern",
            regex=r"\b[A-Z]{3}[0-9]{7}\b",
            score=0.8
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="VOTER_ID",
            patterns=self.PATTERNS,
            context=["voter", "voter id", "voter card", "epic", "election card"]
        )


class GstinRecognizer(PatternRecognizer):
    """Recognizer for Goods and Services Tax Identification Number (GSTIN)."""
    
    PATTERNS = [
        Pattern(
            name="gstin_pattern",
            regex=r"\b[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}\b",
            score=0.85
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="GSTIN",
            patterns=self.PATTERNS,
            context=["gst", "gstin", "tax", "gst number", "goods and services tax"]
        )

    def validate_result(self, pattern_text: str) -> bool:
        return validate_gstin(pattern_text)


class BankAccountRecognizer(PatternRecognizer):
    """Recognizer for Indian Bank Account Numbers (usually 9 to 18 digits)."""
    
    PATTERNS = [
        # To prevent picking up random numbers, we enforce a strict context and a lower default score
        Pattern(
            name="bank_ac_pattern",
            regex=r"\b[0-9]{9,18}\b",
            score=0.4
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="BANK_ACCOUNT",
            patterns=self.PATTERNS,
            context=["account", "acc", "a/c", "account no", "account number", "savings", "current", "bank acc"]
        )


class IfscRecognizer(PatternRecognizer):
    """Recognizer for Indian Financial System Code (IFSC)."""
    
    PATTERNS = [
        Pattern(
            name="ifsc_pattern",
            regex=r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
            score=0.85
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="IFSC",
            patterns=self.PATTERNS,
            context=["ifsc", "ifsc code", "bank code", "branch code", "transfer"]
        )


class UpiRecognizer(PatternRecognizer):
    """Recognizer for UPI IDs / Virtual Payment Addresses."""
    
    PATTERNS = [
        Pattern(
            name="upi_pattern",
            regex=r"\b[a-zA-Z0-9.\-_]{2,256}@[a-zA-Z]{2,64}\b",
            score=0.8
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="UPI_ID",
            patterns=self.PATTERNS,
            context=["upi", "vpa", "pay", "paytm", "gpay", "phonepe", "upi id"]
        )


class GovEmployeeIdRecognizer(PatternRecognizer):
    """Recognizer for Government Employee IDs."""
    
    PATTERNS = [
        Pattern(
            name="gov_emp_pattern",
            regex=r"\bGOV-[A-Z0-9]{5,10}\b|\bEMP-[A-Z0-9]{5,10}\b",
            score=0.8
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="GOV_EMPLOYEE_ID",
            patterns=self.PATTERNS,
            context=["employee id", "gov id", "emp id", "government id", "id card"]
        )


class IndianPhoneRecognizer(PatternRecognizer):
    """Recognizer for Indian Phone Numbers (+91 prefixed or standard 10-digit)."""
    
    PATTERNS = [
        Pattern(
            name="indian_phone_pattern",
            regex=r"\b(?:\+91[\-\s]?)?[6-9]\d{9}\b",
            score=0.75
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="PHONE_NUMBER",
            patterns=self.PATTERNS,
            context=["phone", "mobile", "contact", "call", "ph no", "cell"]
        )


class CustomCreditCardRecognizer(PatternRecognizer):
    """Enhanced Credit Card Recognizer using Luhn Validation."""
    
    PATTERNS = [
        Pattern(
            name="card_pattern",
            regex=r"\b(?:\d[ -]*?){13,19}\b",
            score=0.8
        )
    ]
    
    def __init__(self):
        super().__init__(
            supported_entity="CREDIT_CARD",
            patterns=self.PATTERNS,
            context=["card", "credit card", "debit card", "visa", "mastercard", "amex", "rupay", "card no"]
        )

    def validate_result(self, pattern_text: str) -> bool:
        return validate_luhn(pattern_text)


# --- Unified PII Detector Manager ---

class PiiDetector:
    """Manages text analysis using the Microsoft Presidio Engine and custom Indian PII recognizers."""
    
    def __init__(self):
        # Instantiate Presidio Analyzer
        self.analyzer = AnalyzerEngine()
        
        # Remove default credit card, phone, and email recognizers if we want custom control,
        # but in Presidio it's usually cleaner to add our custom ones as they override or add.
        # Register custom recognizers
        self.analyzer.registry.add_recognizer(AadhaarRecognizer())
        self.analyzer.registry.add_recognizer(PanRecognizer())
        self.analyzer.registry.add_recognizer(PassportRecognizer())
        self.analyzer.registry.add_recognizer(DrivingLicenseRecognizer())
        self.analyzer.registry.add_recognizer(VoterIdRecognizer())
        self.analyzer.registry.add_recognizer(GstinRecognizer())
        self.analyzer.registry.add_recognizer(BankAccountRecognizer())
        self.analyzer.registry.add_recognizer(IfscRecognizer())
        self.analyzer.registry.add_recognizer(UpiRecognizer())
        self.analyzer.registry.add_recognizer(GovEmployeeIdRecognizer())
        self.analyzer.registry.add_recognizer(IndianPhoneRecognizer())
        self.analyzer.registry.add_recognizer(CustomCreditCardRecognizer())

    def scan_text(self, text: str) -> List[Dict[str, Any]]:
        """
        Scans the input text for standard and custom PII entities.
        Returns a simplified list of results including bounding characters.
        """
        if not text or len(text.strip()) == 0:
            return []

        # We scan for both our custom entities and Presidio's standard ones
        entities_to_scan = [
            "AADHAAR", "PAN", "PASSPORT", "DRIVING_LICENSE", "VOTER_ID",
            "GSTIN", "BANK_ACCOUNT", "IFSC", "UPI_ID", "GOV_EMPLOYEE_ID",
            "CREDIT_CARD", "PHONE_NUMBER", "EMAIL_ADDRESS"
        ]

        try:
            results = self.analyzer.analyze(
                text=text,
                language="en",
                entities=entities_to_scan
            )
            
            scanned_entities = []
            for res in results:
                # Extract the snippet of text matching the entity
                val = text[res.start:res.end]
                
                # Check for bank account confidence. Since bank accounts are plain digits,
                # we require context or higher scores. Ignore if score is too low.
                if res.entity_type == "BANK_ACCOUNT" and res.score < 0.5:
                    continue

                scanned_entities.append({
                    "entity_type": res.entity_type,
                    "entity_value": val,
                    "start_char": res.start,
                    "end_char": res.end,
                    "confidence": float(res.score)
                })

            # Sort entities by start_char index
            scanned_entities.sort(key=lambda x: x["start_char"])
            return scanned_entities
            
        except Exception as e:
            logger.error(f"Text analysis failed: {e}")
            raise RuntimeError(f"Failed to scan text: {str(e)}")

# Initialize the detector singleton
detector_engine = PiiDetector()
