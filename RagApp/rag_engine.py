import os
import json
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from transformers import pipeline
import pypdf
import docx

# Directories and index paths
FILES_DIR = os.path.join("RagApp", "static", "files")
INDEX_DIR = os.path.join("RagApp", "static", "vector_store")
FAISS_INDEX_PATH = os.path.join(INDEX_DIR, "index.faiss")
METADATA_PATH = os.path.join(INDEX_DIR, "chunks_metadata.json")

os.makedirs(FILES_DIR, exist_ok=True)
os.makedirs(INDEX_DIR, exist_ok=True)

# Lazy singletons for models to avoid slow boot times
_EMBEDDING_MODEL = None
_QA_PIPELINE = None

def get_embedding_model():
    global _EMBEDDING_MODEL
    if _EMBEDDING_MODEL is None:
        _EMBEDDING_MODEL = SentenceTransformer('all-MiniLM-L6-v2')
    return _EMBEDDING_MODEL

def get_qa_pipeline():
    global _QA_PIPELINE
    if _QA_PIPELINE is None:
        _QA_PIPELINE = pipeline('question-answering', model='distilbert/distilbert-base-uncased-distilled-squad')
    return _QA_PIPELINE

def extract_text_from_file(file_path):
    """Extract plain text from .txt, .md, .pdf, .docx files."""
    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    try:
        if ext == '.pdf':
            reader = pypdf.PdfReader(file_path)
            pages_text = [page.extract_text() for page in reader.pages if page.extract_text()]
            text = "\n".join(pages_text)
        elif ext == '.docx':
            doc = docx.Document(file_path)
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            text = "\n".join(paragraphs)
        else:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                text = f.read()
    except Exception as e:
        print(f"Error extracting text from {file_path}: {e}")
        try:
            with open(file_path, "rb") as f:
                text = f.read().decode('utf-8', errors='ignore')
        except Exception:
            text = ""

    return text.strip()

def chunk_text(text, chunk_size=500, overlap=100):
    """Chunk text into sliding window passages with overlap."""
    if not text:
        return []
    
    paragraphs = [p.strip() for p in text.split('\n') if p.strip()]
    if not paragraphs:
        paragraphs = [text]

    chunks = []
    current_chunk = ""

    for p in paragraphs:
        if len(current_chunk) + len(p) + 1 <= chunk_size:
            current_chunk = (current_chunk + "\n" + p).strip()
        else:
            if current_chunk:
                chunks.append(current_chunk)
            current_chunk = p

    if current_chunk:
        chunks.append(current_chunk)

    final_chunks = []
    for chunk in chunks:
        if len(chunk) <= chunk_size:
            final_chunks.append(chunk)
        else:
            start = 0
            while start < len(chunk):
                end = start + chunk_size
                final_chunks.append(chunk[start:end])
                start += (chunk_size - overlap)

    return final_chunks

def load_vector_store():
    """Load FAISS index and metadata."""
    if os.path.exists(FAISS_INDEX_PATH) and os.path.exists(METADATA_PATH):
        try:
            index = faiss.read_index(FAISS_INDEX_PATH)
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                metadata = json.load(f)
            return index, metadata
        except Exception as e:
            print(f"Error loading vector store: {e}")

    index = faiss.IndexFlatL2(384)
    metadata = []
    return index, metadata

def save_vector_store(index, metadata):
    """Save FAISS index and metadata to disk."""
    faiss.write_index(index, FAISS_INDEX_PATH)
    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

def index_all_documents():
    """Build or rebuild vector index from all files in FILES_DIR."""
    embedding_model = get_embedding_model()
    index = faiss.IndexFlatL2(384)
    metadata = []

    if not os.path.exists(FILES_DIR):
        return index, metadata

    for root, _, files in os.walk(FILES_DIR):
        for fname in files:
            file_path = os.path.join(root, fname)
            text = extract_text_from_file(file_path)
            if not text:
                continue

            chunks = chunk_text(text)
            if not chunks:
                continue

            embeddings = embedding_model.encode(chunks, convert_to_numpy=True)
            faiss.normalize_L2(embeddings)

            index.add(embeddings)
            for i, chunk in enumerate(chunks):
                metadata.append({
                    "filename": fname,
                    "chunk_id": i,
                    "text": chunk
                })

    save_vector_store(index, metadata)
    return index, metadata

def search_documents(query, top_k=5):
    """Search vector store for top matching document chunks."""
    index, metadata = load_vector_store()

    if index.ntotal == 0 and os.path.exists(FILES_DIR) and len(os.listdir(FILES_DIR)) > 0:
        index, metadata = index_all_documents()

    if index.ntotal == 0 or len(metadata) == 0:
        return [], []

    embedding_model = get_embedding_model()
    query_vector = embedding_model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(query_vector)

    distances, indices = index.search(query_vector, min(top_k, index.ntotal))

    results = []
    doc_scores = {}

    for rank, idx in enumerate(indices[0]):
        if idx < 0 or idx >= len(metadata):
            continue
        dist = distances[0][rank]
        similarity = float(max(0.0, 1.0 - (dist / 2.0)))
        item = metadata[idx]
        fname = item["filename"]
        chunk_text = item["text"]

        results.append({
            "filename": fname,
            "score": round(similarity * 100, 2),
            "text": chunk_text
        })

        if fname not in doc_scores or similarity > doc_scores[fname]["score"]:
            doc_scores[fname] = {
                "filename": fname,
                "score": round(similarity * 100, 2),
                "best_chunk": chunk_text
            }

    sorted_docs = sorted(doc_scores.values(), key=lambda x: x["score"], reverse=True)
    return sorted_docs, results

def generate_rag_answer(query):
    """RAG generation pipeline: Retrieve relevant context chunks -> Generate answer using QA model."""
    doc_results, chunk_results = search_documents(query, top_k=5)

    if not chunk_results:
        return {
            "answer": "No relevant documents found in the database. Please upload document context first.",
            "confidence": 0.0,
            "context": "No context available.",
            "sources": []
        }

    context_chunks = [f"[Source: {item['filename']}]\n{item['text']}" for item in chunk_results[:3]]
    combined_context = "\n\n".join(context_chunks)

    qa = get_qa_pipeline()
    try:
        qa_res = qa(question=query, context=combined_context)
        answer = qa_res.get('answer', 'No answer could be generated.')
        score = round(qa_res.get('score', 0.0) * 100, 2)
    except Exception as e:
        answer = f"Error during text generation: {e}"
        score = 0.0

    sources = list(set([item['filename'] for item in chunk_results[:3]]))

    return {
        "answer": answer,
        "confidence": score,
        "context": combined_context,
        "sources": sources
    }
