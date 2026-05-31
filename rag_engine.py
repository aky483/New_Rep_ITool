# rag_engine.py — Hybrid RAG + OpenAI Fallback (PyInstaller-safe)

import os
import sys
from pathlib import Path
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv
from file_processor import DOCUMENT_CHUNKS, DOCUMENT_EMBEDDINGS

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

TOP_K = 4


def cosine_similarity(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def answer_from_document(question: str):
    """Document-grounded answer with confidence"""

    if not DOCUMENT_CHUNKS:
        return None, 0.0

    q_emb = client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    ).data[0].embedding

    q_emb = np.array(q_emb)

    scores = []
    for chunk, emb in zip(DOCUMENT_CHUNKS, DOCUMENT_EMBEDDINGS):
        score = cosine_similarity(q_emb, emb)
        scores.append((score, chunk))

    scores.sort(reverse=True, key=lambda x: x[0])

    best_score = scores[0][0]
    confidence = round(best_score * 100, 2)
    if confidence < 35:
        return None, confidence

    context = "\n\n".join(chunk for _, chunk in scores[:TOP_K])

    prompt = f"""
You are an interview assistant.

STRICT OUTPUT RULES (MANDATORY):
- The answer MUST be structured as a numbered list.
- Each point MUST follow this exact format:

1. **2-3 word heading**: explanation in exactly two short lines.
2. **2–3 word heading**: explanation in exactly two short lines.
3. **2–3 word heading**: explanation in exactly two short lines.

- Headings MUST be bold.
- Headings MUST be only 2-3 words (no more).
- Each explanation MUST be exactly two lines (concise, factual).
- Do NOT use bullet points.
- Do NOT write paragraphs.
- Do NOT add extra text before or after the list.
- Do NOT repeat the answers.
- Do NOT add conclusions or summaries.
- Cover ALL relevant points from the context.

Context:
{context}

Question:
{question}

Answer:
"""



    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2
    )

    answer = response.choices[0].message.content.strip()
    return answer, confidence


def answer_from_openai(question: str):
    """General OpenAI fallback (no document restriction)"""

    prompt = f"""
You are an interview assistant.

STRICT OUTPUT RULES (MANDATORY):
- The answer MUST be a numbered list.
- Each point MUST follow this EXACT format:

1. **2–3 word heading**: explanation in 1–2 concise sentences.
2. **2–3 word heading**: explanation in 1–2 concise sentences.
3. **2–3 word heading**: explanation in 1–2 concise sentences.

IMPORTANT:
- Headings MUST be wrapped in ** ** (markdown bold).
- Keep the heading and explanation on the SAME LINE.
- Do NOT add blank lines between points.
- Do NOT use bullet points.
- Do NOT add extra text before or after the list.

Question:
{question}

Answer:
"""



    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4
    )

    return response.choices[0].message.content.strip()
