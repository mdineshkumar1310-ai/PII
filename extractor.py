import os
import logging
from pathlib import Path
import pandas as pd
from docx import Document
import pdfplumber
from pypdf import PdfReader
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
from app.config import settings

logger = logging.getLogger(__name__)

def configure_tesseract():
    """
    Attempts to locate and configure Tesseract executable path.
    """
    cmd_path = settings.TESSERACT_CMD
    if os.path.exists(cmd_path):
        pytesseract.pytesseract.tesseract_cmd = cmd_path
        logger.info(f"Tesseract configured at: {cmd_path}")
    else:
        logger.warning(
            f"Tesseract not found at default path: '{cmd_path}'. "
            "Will attempt to invoke using system PATH environment."
        )

# Initialize configuration
configure_tesseract()


def extract_text_from_file(file_path: str) -> str:
    """
    Routes the file to the appropriate extraction method based on its extension.
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".txt":
        return extract_txt(file_path)
    elif suffix == ".csv":
        return extract_csv(file_path)
    elif suffix in [".xlsx", ".xls"]:
        return extract_xlsx(file_path)
    elif suffix == ".docx":
        return extract_docx(file_path)
    elif suffix == ".pdf":
        return extract_pdf(file_path)
    elif suffix in [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"]:
        return extract_image(file_path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


def extract_txt(file_path: str) -> str:
    """Extract text from plain text files."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error reading TXT: {e}")
        raise RuntimeError(f"Error reading text file: {str(e)}")


def extract_csv(file_path: str) -> str:
    """Extract and format text from CSV datasets."""
    try:
        df = pd.read_csv(file_path)
        # Convert tabular dataset into readable textual representation
        output = []
        for i, row in df.iterrows():
            row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
            output.append(f"Row {i+1}: {row_str}")
        return "\n".join(output)
    except Exception as e:
        logger.error(f"Error reading CSV: {e}")
        # Fallback to plain text read if pandas fails
        return extract_txt(file_path)


def extract_xlsx(file_path: str) -> str:
    """Extract and format text from Excel spreadsheets."""
    try:
        excel_file = pd.ExcelFile(file_path)
        output = []
        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(file_path, sheet_name=sheet_name)
            output.append(f"--- Sheet: {sheet_name} ---")
            for i, row in df.iterrows():
                row_str = " | ".join([f"{col}: {val}" for col, val in row.items() if pd.notna(val)])
                output.append(f"Row {i+1}: {row_str}")
        return "\n".join(output)
    except Exception as e:
        logger.error(f"Error reading XLSX: {e}")
        raise RuntimeError(f"Error reading Excel file: {str(e)}")


def extract_docx(file_path: str) -> str:
    """Extract text and table contents from Word files."""
    try:
        doc = Document(file_path)
        full_text = []
        
        # Extract paragraph text
        for para in doc.paragraphs:
            if para.text.strip():
                full_text.append(para.text)
                
        # Extract table text
        for table in doc.tables:
            for row in table.rows:
                row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_text:
                    full_text.append(" | ".join(row_text))
                    
        return "\n".join(full_text)
    except Exception as e:
        logger.error(f"Error reading DOCX: {e}")
        raise RuntimeError(f"Error reading Word file: {str(e)}")


def extract_pdf(file_path: str) -> str:
    """
    Extracts text from PDF files.
    First tries digital extraction; if no text is found, falls back to OCR.
    """
    extracted_text = []
    
    try:
        # Try digital extraction with pdfplumber (gives clean layouts)
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted_text.append(text)
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed: {e}. Trying pypdf...")

    # If pdfplumber failed or returned empty text, try pypdf as fallback
    if not extracted_text:
        try:
            reader = PdfReader(file_path)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    extracted_text.append(text)
        except Exception as e:
            logger.error(f"pypdf extraction failed: {e}")

    full_text = "\n".join(extracted_text).strip()

    # If still no text is extracted, the PDF is likely scanned. Trigger OCR.
    if len(full_text) < 10:
        logger.info("PDF has minimal text. Triggering OCR process...")
        return extract_scanned_pdf(file_path)

    return full_text


def extract_image(file_path: str) -> str:
    """Run Tesseract OCR on an image file."""
    try:
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text
    except Exception as e:
        logger.error(f"OCR image extraction failed: {e}")
        raise RuntimeError(
            "OCR failed on image. Please check if Tesseract is installed and path is configured."
        )


def extract_scanned_pdf(file_path: str) -> str:
    """
    Converts PDF pages into images and runs OCR on each page.
    Requires Poppler (for pdf2image) and Tesseract.
    """
    try:
        # Note: poppler_path can be added if users have poppler in a custom folder
        pages = convert_from_path(file_path)
        ocr_text = []
        for i, page in enumerate(pages):
            logger.info(f"OCRing Page {i+1}/{len(pages)}")
            text = pytesseract.image_to_string(page)
            ocr_text.append(text)
        return "\n".join(ocr_text)
    except Exception as e:
        logger.error(f"Scanned PDF OCR failed: {e}")
        raise RuntimeError(
            f"Failed to extract scanned PDF: {e}. "
            "Note: This operation requires Poppler and Tesseract OCR to be installed on your system."
        )
