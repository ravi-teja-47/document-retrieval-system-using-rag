import os
import sys

# Ensure Django settings are available
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Rag.settings')
import django
django.setup()

from RagApp import rag_engine

print("--- Step 1: Indexing All Files ---")
index, metadata = rag_engine.index_all_documents()
print(f"Total chunks indexed in FAISS: {index.ntotal}")
print(f"Metadata entries: {len(metadata)}")

if len(metadata) > 0:
    print(f"Sample chunk: {metadata[0]}")

print("\n--- Step 2: Testing Vector Search ---")
query = "What is RAG or Document Retrieval?"
doc_results, chunk_results = rag_engine.search_documents(query, top_k=3)
print(f"Query: '{query}'")
print(f"Doc Results: {doc_results}")
print(f"Chunk Results Count: {len(chunk_results)}")

print("\n--- Step 3: Testing RAG QA Generation ---")
answer_data = rag_engine.generate_rag_answer("What is the capital of India?")
print(f"Answer Data: {answer_data}")

print("\n--- All Pipeline Steps Completed Successfully ---")
