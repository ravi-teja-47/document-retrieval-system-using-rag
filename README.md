# Document Retrieval System using RAG (Retrieval-Augmented Generation)

A modern, high-performance web application built with **Django**, **Hugging Face Transformers**, **FAISS**, and **Sentence-Transformers** for document text extraction, vector indexing, similarity search, and context-augmented text generation.

---

## 🌟 Key Features

- **Multi-Format Document Parsing**: Automatically extracts text from `.pdf`, `.docx`, `.txt`, `.md`, `.json`, and `.csv` files.
- **Sliding-Window Text Chunking**: Breaks long documents into overlapping passages (500 characters with 100 character overlap) to preserve semantic context.
- **Persistent FAISS Vector Index**: Encodes document chunks into 384-dimensional dense vectors using `sentence-transformers/all-MiniLM-L6-v2` and indexes them with FAISS (`IndexFlatL2`).
- **Semantic Similarity Search**: Performs real-time vector search across uploaded documents and ranks results with relevance confidence scores.
- **RAG Context QA Generation**: Dynamically retrieves relevant text chunks from uploaded documents and feeds them as context into a Question-Answering model (`distilbert-base-uncased-distilled-squad`) to generate precise answers with source attribution.
- **Django ORM & Session Security**: Uses SQLite database models (`UserAccount`, `UploadedDocument`) and Django sessions for secure user authentication and document tracking.
- **Interactive Web Interface**: Complete UI for user registration, login, document upload, vector search retrieval, and RAG QA generation.

---

## 🛠️ Tech Stack

- **Backend Framework**: Django 3.2+
- **Database**: SQLite (Django ORM)
- **Machine Learning / NLP**:
  - `transformers` (Hugging Face)
  - `sentence-transformers` (`all-MiniLM-L6-v2`)
  - `torch` (PyTorch)
  - `faiss-cpu` (Facebook AI Similarity Search)
- **Document Parsers**: `pypdf`, `python-docx`
- **Frontend**: HTML5, Vanilla CSS3, JavaScript

---

## 📁 Project Structure

```text
RAG/
├── manage.py                   # Django management script
├── requirements.txt            # Python dependencies
├── README.md                   # Project documentation
├── test_rag.py                 # End-to-end RAG pipeline test script
├── db.sqlite3                  # SQLite database
├── Rag/                        # Core Django project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── RagApp/                     # Main RAG application module
    ├── models.py               # Django ORM models (UserAccount, UploadedDocument)
    ├── rag_engine.py           # RAG pipeline (Parsing, Chunking, FAISS, QA Generation)
    ├── views.py                # Web views and API controllers
    ├── urls.py                 # App URL routing
    ├── static/
    │   ├── files/              # Uploaded user documents
    │   └── vector_store/       # FAISS vector index & metadata
    └── templates/              # HTML templates
        ├── index.html
        ├── UserLogin.html
        ├── Register.html
        ├── UploadDocument.html
        ├── Retrieval.html
        ├── Generation.html
        └── UserScreen.html
```

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure you have **Python 3.9+** installed on your system.

### 2. Install Dependencies
Install all required packages from `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 3. Run Database Migrations
Initialize the SQLite database schema:
```bash
python manage.py migrate
```

### 4. Start the Application Server
Run the Django development server:
```bash
python manage.py runserver
```

Open your web browser and navigate to:
```text
http://127.0.0.1:8000/index.html
```

---

## 🧪 Testing the RAG Pipeline

You can run the standalone verification script to test document parsing, FAISS vector indexing, similarity search, and RAG QA generation end-to-end:

```bash
python test_rag.py
```

### Sample Output:
```text
--- Step 1: Indexing All Files ---
Total chunks indexed in FAISS: 11

--- Step 2: Testing Vector Search ---
Query: 'What is RAG or Document Retrieval?'
Doc Results: [{'filename': 'rag.txt', 'score': 70.93}]

--- Step 3: Testing RAG QA Generation ---
Answer Data: {
  'answer': 'delhi',
  'confidence': 99.06,
  'sources': ['test.txt']
}
--- All Pipeline Steps Completed Successfully ---
```

---

## 📖 How to Use the Application

1. **User Registration & Login**: Create an account or log in via the User Login page.
2. **Upload Document**: Upload any `.pdf`, `.docx`, or `.txt` file on the **Upload Document** screen. The file will automatically be parsed, chunked, and indexed into the FAISS vector database.
3. **Document Retrieval**: Enter search terms in **RAG Document Retrieval** to perform semantic vector search and view top matching documents with confidence scores and text snippets.
4. **RAG Text Generation**: Ask questions in **RAG Text Generation**. The system retrieves matching passages from your uploaded files, generates an answer, displays confidence metrics, and lists source documents.

---

## 🔒 Security & Best Practices

- Standardized Django ORM parameterization prevents SQL Injection.
- User authentication state is managed safely via `request.session`.
- Machine learning models are lazy-loaded to optimize server startup times.
