import io
from docx import Document
import openpyxl
import pandas as pd
import PyPDF2


# -----------------------------
# PDF extractor
# -----------------------------
def extract_pdf_content(file_data):
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_data))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
        return text.strip()
    except Exception as e:
        return f"Error extracting PDF content: {e}"


# -----------------------------
# DOCX extractor
# -----------------------------
def extract_docx_content(file_data):
    try:
        doc = Document(io.BytesIO(file_data))
        return "\n".join([para.text for para in doc.paragraphs if para.text.strip()]).strip()
    except Exception as e:
        return f"Error extracting Word content: {e}"


# -----------------------------
# Excel extractor (XLSX)
# -----------------------------
def extract_excel_content(file_data):
    try:
        wb = openpyxl.load_workbook(io.BytesIO(file_data), read_only=True, data_only=True)
        text = ""
        for sheet in wb:
            for row in sheet.iter_rows(values_only=True):
                text += " ".join([str(cell) for cell in row if cell is not None]) + "\n"
        return text.strip()
    except Exception as e:
        return f"Error extracting Excel content: {e}"


# -----------------------------
# CSV extractor
# -----------------------------
def extract_csv_content(file_data):
    try:
        df = pd.read_csv(io.BytesIO(file_data), encoding="utf-8", errors="ignore")
        return df.to_string(index=False)
    except Exception as e:
        return f"Error extracting CSV content: {e}"
