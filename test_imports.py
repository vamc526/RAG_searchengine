"""Test script to check for import errors"""
import sys

def test_imports():
    """Test all critical imports"""
    errors = []
    
    print("Testing imports...")
    
    # Core dependencies
    try:
        import fastapi
        print("✓ FastAPI")
    except ImportError as e:
        errors.append(f"FastAPI: {e}")
        print(f"✗ FastAPI: {e}")
    
    try:
        import uvicorn
        print("✓ Uvicorn")
    except ImportError as e:
        errors.append(f"Uvicorn: {e}")
        print(f"✗ Uvicorn: {e}")
    
    try:
        from pydantic_settings import BaseSettings
        print("✓ Pydantic Settings")
    except ImportError as e:
        errors.append(f"Pydantic Settings: {e}")
        print(f"✗ Pydantic Settings: {e}")
    
    # Vector databases
    try:
        import chromadb
        print("✓ ChromaDB")
    except ImportError as e:
        errors.append(f"ChromaDB: {e}")
        print(f"✗ ChromaDB: {e}")
    
    try:
        import faiss
        print("✓ FAISS")
    except ImportError as e:
        errors.append(f"FAISS: {e}")
        print(f"✗ FAISS: {e}")
    
    # ML Models
    try:
        from sentence_transformers import SentenceTransformer
        print("✓ Sentence Transformers")
    except ImportError as e:
        errors.append(f"Sentence Transformers: {e}")
        print(f"✗ Sentence Transformers: {e}")
    
    try:
        import torch
        print("✓ PyTorch")
    except ImportError as e:
        errors.append(f"PyTorch: {e}")
        print(f"✗ PyTorch: {e}")
    
    try:
        import clip
        print("✓ CLIP")
    except ImportError as e:
        print(f"⚠ CLIP: {e} (optional)")
    
    # File processors
    try:
        import PyPDF2
        print("✓ PyPDF2")
    except ImportError as e:
        errors.append(f"PyPDF2: {e}")
        print(f"✗ PyPDF2: {e}")
    
    try:
        from PIL import Image
        print("✓ Pillow")
    except ImportError as e:
        errors.append(f"Pillow: {e}")
        print(f"✗ Pillow: {e}")
    
    try:
        import docx
        print("✓ python-docx")
    except ImportError as e:
        errors.append(f"python-docx: {e}")
        print(f"✗ python-docx: {e}")
    
    # Test app imports
    print("\nTesting app imports...")
    try:
        from app.config import settings
        print("✓ app.config")
    except Exception as e:
        errors.append(f"app.config: {e}")
        print(f"✗ app.config: {e}")
    
    try:
        from app.vectorstore.manager import VectorStoreManager
        print("✓ app.vectorstore.manager")
    except Exception as e:
        errors.append(f"app.vectorstore.manager: {e}")
        print(f"✗ app.vectorstore.manager: {e}")
    
    try:
        from app.embeddings.generator import EmbeddingGenerator
        print("✓ app.embeddings.generator")
    except Exception as e:
        errors.append(f"app.embeddings.generator: {e}")
        print(f"✗ app.embeddings.generator: {e}")
    
    try:
        from app.processors import PDFProcessor
        print("✓ app.processors")
    except Exception as e:
        errors.append(f"app.processors: {e}")
        print(f"✗ app.processors: {e}")
    
    try:
        from app.api.dependencies import get_vector_store
        print("✓ app.api.dependencies")
    except Exception as e:
        errors.append(f"app.api.dependencies: {e}")
        print(f"✗ app.api.dependencies: {e}")
    
    try:
        from app.main import app
        print("✓ app.main")
    except Exception as e:
        errors.append(f"app.main: {e}")
        print(f"✗ app.main: {e}")
    
    print("\n" + "="*50)
    if errors:
        print(f"Found {len(errors)} error(s):")
        for error in errors:
            print(f"  - {error}")
        return False
    else:
        print("All imports successful!")
        return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
