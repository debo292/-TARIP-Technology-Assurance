import io, json
from pathlib import Path
import pandas as pd
from core.config import MAX_UPLOAD_BYTES, MAX_TEXT_CHARS

ALLOWED = {".txt", ".md", ".csv", ".pdf", ".json"}

def extract_text(filename, raw):
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED:
        raise ValueError("Unsupported file type. Use TXT, MD, CSV, JSON or text-based PDF.")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise ValueError("File exceeds the 10 MB prototype limit.")
    if not raw:
        raise ValueError("The selected file is empty.")
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
            reader = PdfReader(io.BytesIO(raw))
            if len(reader.pages) > 100:
                raise ValueError("PDF exceeds the 100-page prototype limit.")
            text = "\n".join(p.extract_text() or "" for p in reader.pages)
        except ImportError as exc:
            raise ValueError("Install pypdf to read PDF files.") from exc
    elif suffix == ".csv":
        text = pd.read_csv(io.BytesIO(raw), dtype=str, keep_default_na=False).to_string(index=False)
    elif suffix == ".json":
        obj = json.loads(raw.decode("utf-8-sig"))
        text = json.dumps(obj, indent=2, ensure_ascii=False)
    else:
        text = raw.decode("utf-8-sig")
    text = text.strip()
    if not text:
        raise ValueError("No selectable text was extracted. Scanned PDF OCR is not included.")
    return text[:MAX_TEXT_CHARS]

def evidence_snippets(text, terms, window=180, limit=8):
    lines = [x.strip() for x in text.splitlines() if x.strip()]
    hits=[]
    terms=[t.lower() for t in terms if t]
    for idx,line in enumerate(lines):
        if any(term in line.lower() for term in terms):
            hits.append({"line_reference": idx+1, "excerpt": line[:window]})
            if len(hits)>=limit: break
    return hits
