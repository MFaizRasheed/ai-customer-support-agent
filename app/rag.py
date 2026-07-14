import os

import faiss
import numpy as np
from pypdf import PdfReader

from sentence_transformers import SentenceTransformer
from app.logging import logger

# Lazy-loaded embedding model (loaded on first use)
_embedding_model = None

# Absolute path to docs directory
DOCS_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "docs")


def get_embedding_model():
    """Lazy-load the embedding model."""
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def read_pdf(filepath):
    """Extract text from a PDF file."""
    reader = PdfReader(filepath)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text


def load_documents():
    """Load all supported documents (.txt and .pdf) from docs directory."""
    documents = []

    for filename in os.listdir(DOCS_PATH):
        # Skip __init__.py and other non-document files
        if filename.startswith("__"):
            continue

        filepath = os.path.join(DOCS_PATH, filename)
        ext = os.path.splitext(filename)[1].lower()

        try:
            if ext == ".txt":
                with open(filepath, "r", encoding="utf-8") as f:
                    text = f.read()
                documents.append({"source": filename, "content": text})

            elif ext == ".pdf":
                text = read_pdf(filepath)
                if text.strip():  # Only add if PDF has extractable text
                    documents.append({"source": filename, "content": text})

        except Exception as e:
            logger.warning(f"Failed to load {filename}: {e}")

    return documents


def chunk_text(text, chunk_size=500):

    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(text[i : i + chunk_size])

    return chunks


documents = []
index = None


def build_index():

    global documents
    global index

    embedding_model = get_embedding_model()

    loaded_docs = load_documents()

    chunks = []

    for doc in loaded_docs:
        for chunk in chunk_text(doc["content"]):
            chunks.append({"source": doc["source"], "content": chunk})

    documents = chunks

    embeddings = embedding_model.encode([c["content"] for c in chunks])

    embeddings = np.array(embeddings).astype("float32")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)


def search_documents(query, top_k=3):

    if index is None:
        return []

    embedding_model = get_embedding_model()

    query_embedding = embedding_model.encode([query])

    query_embedding = np.array(query_embedding).astype("float32")

    distances, indices = index.search(query_embedding, min(top_k, len(documents)))

    results = []

    for idx in indices[0]:
        if idx < len(documents):
            results.append(documents[idx])

    return results
