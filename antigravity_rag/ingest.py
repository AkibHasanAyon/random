import os
import pdfplumber
import mammoth
import pandas as pd
from typing import List, Dict, Any
from .utils import logger

def load_file(file_path: str) -> List[Dict[str, Any]]:
    """
    Load a file and return a list of documents (one per page/row/chunk).
    """
    ext = os.path.splitext(file_path)[1].lower()
    if ext == ".pdf":
        return load_pdf(file_path)
    elif ext == ".docx":
        return load_docx(file_path)
    elif ext == ".csv":
        return load_csv(file_path)
    elif ext == ".txt":
        return load_txt(file_path)
    else:
        logger.warning(f"Unsupported file type: {ext}")
        return []

def load_pdf(file_path: str) -> List[Dict[str, Any]]:
    docs = []
    try:
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    docs.append({
                        "content": text,
                        "metadata": {
                            "source": os.path.basename(file_path),
                            "page": i + 1,
                            "filetype": "pdf"
                        }
                    })
    except Exception as e:
        logger.error(f"Error loading PDF {file_path}: {e}")
    return docs

def load_docx(file_path: str) -> List[Dict[str, Any]]:
    docs = []
    try:
        with open(file_path, "rb") as docx_file:
            result = mammoth.extract_raw_text(docx_file)
            text = result.value
            if text:
                docs.append({
                    "content": text,
                    "metadata": {
                        "source": os.path.basename(file_path),
                        "filetype": "docx"
                    }
                })
    except Exception as e:
        logger.error(f"Error loading DOCX {file_path}: {e}")
    return docs

def load_csv(file_path: str) -> List[Dict[str, Any]]:
    docs = []
    try:
        df = pd.read_csv(file_path)
        for i, row in df.iterrows():
            content = "\n".join([f"{k}: {v}" for k, v in row.items()])
            docs.append({
                "content": content,
                "metadata": {
                    "source": os.path.basename(file_path),
                    "row": i + 1,
                    "filetype": "csv"
                }
            })
    except Exception as e:
        logger.error(f"Error loading CSV {file_path}: {e}")
    return docs

def load_txt(file_path: str) -> List[Dict[str, Any]]:
    docs = []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()
            if text:
                docs.append({
                    "content": text,
                    "metadata": {
                        "source": os.path.basename(file_path),
                        "filetype": "txt"
                    }
                })
    except Exception as e:
        logger.error(f"Error loading TXT {file_path}: {e}")
    return docs

def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
    """
    Simple sliding window chunking.
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap
    return chunks

def process_documents(docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Chunk documents and prepare for embedding.
    """
    chunked_docs = []
    for doc in docs:
        chunks = chunk_text(doc["content"])
        for i, chunk in enumerate(chunks):
            meta = doc["metadata"].copy()
            meta["chunk_index"] = i
            chunked_docs.append({
                "content": chunk,
                "metadata": meta
            })
    return chunked_docs
