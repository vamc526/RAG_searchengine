"""API dependencies"""
from app.vectorstore.manager import VectorStoreManager
from app.embeddings.generator import EmbeddingGenerator
from app.processors import (
    PDFProcessor, ImageProcessor, TextProcessor,
    AudioProcessor, VideoProcessor
)

# Initialize global instances (lazy loading to avoid import-time errors)
_vector_store = None
_embedding_generator = None
_processors = None

def _init_instances():
    """Initialize instances lazily"""
    global _vector_store, _embedding_generator, _processors
    
    if _vector_store is None:
        _vector_store = VectorStoreManager()
    
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator()
    
    if _processors is None:
        _processors = [
            PDFProcessor(),
            ImageProcessor(),
            TextProcessor(),
            AudioProcessor(),
            VideoProcessor(),
        ]
    
    return _vector_store, _embedding_generator, _processors

def get_vector_store() -> VectorStoreManager:
    """Get vector store instance"""
    vector_store, _, _ = _init_instances()
    return vector_store

def get_embedding_generator() -> EmbeddingGenerator:
    """Get embedding generator instance"""
    _, embedding_generator, _ = _init_instances()
    return embedding_generator

def get_processors():
    """Get all file processors"""
    _, _, processors = _init_instances()
    return processors
