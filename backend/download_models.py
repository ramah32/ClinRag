import os
from fastembed import TextEmbedding, SparseTextEmbedding

def download():
    print("📥 Pre-downloading dense embedding model...")
    TextEmbedding("sentence-transformers/all-MiniLM-L6-v2")
    
    print("📥 Pre-downloading sparse embedding model...")
    SparseTextEmbedding("Qdrant/bm25")
    
    print("✅ Model pre-download complete!")

if __name__ == "__main__":
    download()
