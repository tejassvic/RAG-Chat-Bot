import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import re
import unicodedata
import fitz
import docx
import pandas as pd
from pathlib import Path
from bs4 import BeautifulSoup
from config import TEXT_OUTPUT_DIR, FILE_OUTPUT_DIR


def normalize_text(text):
    """Clean text: remove non-ASCII, emojis, HTML, and normalize spacing."""
    text = BeautifulSoup(text, "html.parser").get_text(separator=" ")
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^\x20-\x7E\n]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text


def extract_text_from_pdf(filepath):
    """Extract readable text from PDF."""
    text = ""
    with fitz.open(filepath) as doc:
        for page in doc:
            text += page.get_text("text") + "\n"
    return text


def extract_text_from_docx(filepath):
    """Extract text from Word file."""
    doc = docx.Document(filepath)
    return "\n".join([p.text for p in doc.paragraphs])


def extract_text_from_excel(filepath):
    """Extract all visible text from Excel sheets."""
    text = ""
    xls = pd.ExcelFile(filepath)
    for sheet_name in xls.sheet_names:
        df = xls.parse(sheet_name)
        text += df.to_string(index=False, header=False) + "\n"
    return text


def extract_text(filepath):
    """Auto-detect file type and extract text."""
    ext = Path(filepath).suffix.lower()
    try:
        if ext == ".pdf":
            return extract_text_from_pdf(filepath)
        elif ext == ".docx":
            return extract_text_from_docx(filepath)
        elif ext in [".xls", ".xlsx"]:
            return extract_text_from_excel(filepath)
        elif ext in [".txt", ".html"]:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        else:
            print(f"[SKIP] Unsupported file: {filepath}")
            return ""
    except Exception as e:
        print(f"[ERROR] Failed reading {filepath}: {e}")
        return ""


def clean_and_rewrite(filepath):
    """Read file, clean text, and save to a new folder with .txt extension."""
    print(f"[CLEANING] {filepath}")
    raw_text = extract_text(filepath)
    clean_text = normalize_text(raw_text)
    
    if not clean_text.strip():
        print(f"[EMPTY] {filepath} (no text found)")
        return

    # Create a new path in the TEXT_OUTPUT_DIR, preserving subdirectories
    relative_path = Path(filepath).relative_to(FILE_OUTPUT_DIR)
    new_path = Path(TEXT_OUTPUT_DIR) / relative_path.with_suffix(".txt")

    # Ensure the destination directory exists
    new_path.parent.mkdir(parents=True, exist_ok=True)

    with open(new_path, "w", encoding="utf-8") as f:
        f.write(clean_text)
    print(f"[SAVED] {new_path}")


def process_folder():
    """Process every file in FILE_OUTPUT_DIR recursively."""
    os.makedirs(TEXT_OUTPUT_DIR, exist_ok=True)
    for root, _, files in os.walk(FILE_OUTPUT_DIR):
        for file in files:
            path = os.path.join(root, file)
            clean_and_rewrite(path)

if __name__ == "__main__":
    process_folder()
    print("Done")
