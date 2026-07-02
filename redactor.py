import os
import re
import logging
import pandas as pd
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from app.config import settings

logger = logging.getLogger(__name__)

def mask_value(value: str, entity_type: str, redact_char: str = "*", redact_all: bool = True) -> str:
    """Masks a PII value based on configuration."""
    if redact_all:
        return f"[{entity_type}]"
    
    # Partial masking logic: keep the last 4 characters visible, mask the rest
    cleaned_val = value.strip()
    if len(cleaned_val) > 4:
        # Keep last 4 digits, replace rest with redact_char
        return redact_char * (len(cleaned_val) - 4) + cleaned_val[-4:]
    return redact_char * len(cleaned_val)


def redact_text_content(
    text: str, 
    entities: list, 
    redact_char: str = "*", 
    redact_all: bool = True, 
    selected_types: list = None
) -> str:
    """
    Applies text redaction based on list of entities and offsets.
    Performs edits in reverse order of character offsets to prevent offset shifting.
    """
    if not text:
        return text

    # Filter entities based on selected types if specified
    filtered_entities = entities
    if selected_types:
        filtered_entities = [e for e in entities if e["entity_type"] in selected_types]

    # Sort entities in descending order of their start_char offset
    # This prevents shifting offsets when we replace segments of different lengths
    sorted_entities = sorted(filtered_entities, key=lambda x: x["start_char"], reverse=True)
    
    redacted_text = text
    for entity in sorted_entities:
        start = entity["start_char"]
        end = entity["end_char"]
        val = redacted_text[start:end]
        mask = mask_value(val, entity["entity_type"], redact_char, redact_all)
        
        redacted_text = redacted_text[:start] + mask + redacted_text[end:]
        
    return redacted_text


def redact_file(
    file_path: str,
    entities: list,
    output_path: str,
    redact_char: str = "*",
    redact_all: bool = True,
    selected_types: list = None
) -> str:
    """
    Detects file extension and performs in-place format specific redaction.
    Saves the redacted version to output_path.
    """
    ext = os.path.splitext(file_path)[1].lower()
    
    if ext == ".txt":
        return redact_txt(file_path, entities, output_path, redact_char, redact_all, selected_types)
    elif ext == ".csv":
        return redact_csv(file_path, entities, output_path, redact_char, redact_all, selected_types)
    elif ext in [".xlsx", ".xls"]:
        return redact_xlsx(file_path, entities, output_path, redact_char, redact_all, selected_types)
    elif ext == ".docx":
        return redact_docx(file_path, entities, output_path, redact_char, redact_all, selected_types)
    elif ext == ".pdf":
        return redact_pdf(file_path, entities, output_path, redact_char, redact_all, selected_types)
    elif ext in [".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"]:
        # For images, we export a redacted text file since modifying pixel boxes
        # is prone to misalignment. We append a .txt extension.
        txt_output = output_path + ".txt"
        return redact_txt(file_path, entities, txt_output, redact_char, redact_all, selected_types)
    else:
        raise ValueError(f"Redaction not supported for format: {ext}")


def redact_txt(
    file_path: str,
    entities: list,
    output_path: str,
    redact_char: str,
    redact_all: bool,
    selected_types: list
) -> str:
    """Reads a text file, applies redaction mapping, and writes to output."""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        redacted = redact_text_content(content, entities, redact_char, redact_all, selected_types)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(redacted)
        return output_path
    except Exception as e:
        logger.error(f"Failed to redact TXT: {e}")
        raise RuntimeError(f"TXT Redaction failed: {e}")


def redact_csv(
    file_path: str,
    entities: list,
    output_path: str,
    redact_char: str,
    redact_all: bool,
    selected_types: list
) -> str:
    """Redacts PII matches found in CSV rows and cells."""
    try:
        df = pd.read_csv(file_path)
        # We iterate over values and mask occurrences matching entity values
        entity_values = [e["entity_value"] for e in entities if not selected_types or e["entity_type"] in selected_types]
        
        def redact_cell(val):
            if pd.isna(val):
                return val
            val_str = str(val)
            for entity in entities:
                if selected_types and entity["entity_type"] not in selected_types:
                    continue
                orig_val = entity["entity_value"]
                if orig_val in val_str:
                    mask = mask_value(orig_val, entity["entity_type"], redact_char, redact_all)
                    # Replace all occurrences of that specific PII string in this cell
                    val_str = val_str.replace(orig_val, mask)
            return val_str

        redacted_df = df.map(redact_cell)
        redacted_df.to_csv(output_path, index=False)
        return output_path
    except Exception as e:
        logger.error(f"Failed to redact CSV: {e}")
        raise RuntimeError(f"CSV Redaction failed: {e}")


def redact_xlsx(
    file_path: str,
    entities: list,
    output_path: str,
    redact_char: str,
    redact_all: bool,
    selected_types: list
) -> str:
    """Redacts PII matches found in Excel sheets."""
    try:
        # Load excel file sheets
        xls = pd.ExcelFile(file_path)
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            for sheet_name in xls.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                def redact_cell(val):
                    if pd.isna(val):
                        return val
                    val_str = str(val)
                    for entity in entities:
                        if selected_types and entity["entity_type"] not in selected_types:
                            continue
                        orig_val = entity["entity_value"]
                        if orig_val in val_str:
                            mask = mask_value(orig_val, entity["entity_type"], redact_char, redact_all)
                            val_str = val_str.replace(orig_val, mask)
                    return val_str

                redacted_df = df.map(redact_cell)
                redacted_df.to_excel(writer, sheet_name=sheet_name, index=False)
        return output_path
    except Exception as e:
        logger.error(f"Failed to redact XLSX: {e}")
        raise RuntimeError(f"Excel Redaction failed: {e}")


def redact_docx(
    file_path: str,
    entities: list,
    output_path: str,
    redact_char: str,
    redact_all: bool,
    selected_types: list
) -> str:
    """Redacts paragraphs and tables inside a Word DOCX document."""
    try:
        doc = Document(file_path)
        
        def redact_text(text):
            for entity in entities:
                if selected_types and entity["entity_type"] not in selected_types:
                    continue
                orig = entity["entity_value"]
                if orig in text:
                    mask = mask_value(orig, entity["entity_type"], redact_char, redact_all)
                    text = text.replace(orig, mask)
            return text

        # Redact paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                para.text = redact_text(para.text)

        # Redact tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        cell.text = redact_text(cell.text)
                        
        doc.save(output_path)
        return output_path
    except Exception as e:
        logger.error(f"Failed to redact DOCX: {e}")
        raise RuntimeError(f"Word Redaction failed: {e}")


def redact_pdf(
    file_path: str,
    entities: list,
    output_path: str,
    redact_char: str,
    redact_all: bool,
    selected_types: list
) -> str:
    """
    Extracts text from PDF, applies redactions, and rebuilds the text layout
    as a clean PDF to prevent binary PDF corruption.
    """
    try:
        # Import standard extraction to get the text layout
        from app.core.extractor import extract_pdf
        raw_text = extract_pdf(file_path)
        
        # Redact text
        redacted = redact_text_content(raw_text, entities, redact_char, redact_all, selected_types)
        
        # Build new PDF with reportlab
        doc = SimpleDocTemplate(output_path, pagesize=letter)
        styles = getSampleStyleSheet()
        normal_style = styles['Normal']
        normal_style.fontSize = 10
        normal_style.leading = 14
        
        story = []
        # Split text by lines to keep formatting
        lines = redacted.split("\n")
        for line in lines:
            if line.strip():
                # Escape HTML tags from text to avoid XML errors in ReportLab
                clean_line = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                story.append(Paragraph(clean_line, normal_style))
            else:
                story.append(Spacer(1, 10))
                
        doc.build(story)
        return output_path
    except Exception as e:
        logger.error(f"Failed to redact PDF: {e}")
        raise RuntimeError(f"PDF Redaction failed: {e}")
