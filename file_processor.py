# file_processor.py — Production RAG Processor (PyInstaller-safe)

import os
import sys
from pathlib import Path
import csv
import re
import numpy as np
from PyPDF2 import PdfReader
from docx import Document
from pptx import Presentation
from openai import OpenAI
from dotenv import load_dotenv

# ======================================================
# Load .env correctly (works in EXE + normal Python)
# ======================================================
if getattr(sys, "frozen", False):
    base_path = Path(sys._MEIPASS)
else:
    base_path = Path(__file__).parent

load_dotenv(base_path / ".env")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY not found. Ensure .env is bundled with the application."
    )

client = OpenAI(api_key=OPENAI_API_KEY)

# ===============================
# GLOBAL DOCUMENT STORE
# ===============================
DOCUMENT_CHUNKS = []
DOCUMENT_EMBEDDINGS = []

EMBEDDING_MODEL = "text-embedding-3-small"

# ===============================
# STREAMING CHUNKER (BEST PRACTICE)
# ===============================
def stream_chunks(text, max_words=300):
    paragraphs = [p.strip() for p in text.split("\n") if len(p.strip()) > 40]
    buf = []

    for p in paragraphs:
        words = p.split()
        if len(buf) + len(words) <= max_words:
            buf.extend(words)
        else:
            yield " ".join(buf)
            buf = words[:]

    if buf:
        yield " ".join(buf)

# ===============================
# TEXT EXTRACTION
# ===============================
def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    text = ""

    if ext == ".pdf":
        reader = PdfReader(path)
        for p in reader.pages:
            if p.extract_text():
                text += p.extract_text() + "\n"

    elif ext == ".docx":
        doc = Document(path)
        for p in doc.paragraphs:
            text += p.text + "\n"

    elif ext == ".pptx":
        prs = Presentation(path)
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text += shape.text + "\n"

    elif ext == ".csv":
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                text += " ".join(row) + "\n"

    else:
        raise ValueError("Unsupported file type")

    return text

# ===============================
# NORMALIZATION
# ===============================
def normalize_text(text: str) -> str:
    text = re.sub(r"\n{2,}", "\n", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()

# ===============================
# MAIN ENTRY
# ===============================
def process_file(path):
    global DOCUMENT_CHUNKS, DOCUMENT_EMBEDDINGS

    raw_text = extract_text(path)
    text = normalize_text(raw_text)

    DOCUMENT_CHUNKS.clear()
    DOCUMENT_EMBEDDINGS.clear()

    for chunk in stream_chunks(text):
        emb = client.embeddings.create(
            model=EMBEDDING_MODEL,
            input=chunk
        ).data[0].embedding

        DOCUMENT_CHUNKS.append(chunk)
        DOCUMENT_EMBEDDINGS.append(np.array(emb))

    return len(DOCUMENT_CHUNKS)