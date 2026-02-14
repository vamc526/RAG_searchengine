"""Configuration management for the application"""
import os
from typing import Literal
from dotenv import load_dotenv

load_dotenv()

# Try to import pydantic_settings, fallback to pydantic if not available
try:
    from pydantic_settings import BaseSettings
except ImportError:
    try:
        from pydantic import BaseSettings
    except ImportError:
        raise ImportError(
            "Please install dependencies: pip install pydantic-settings or pip install -r requirements.txt"
        )


class Settings(BaseSettings):
    """Application settings"""
    
    # Vector Database
    vector_db_type: Literal["chromadb", "faiss"] = os.getenv("VECTOR_DB_TYPE", "chromadb")
    chroma_db_path: str = os.getenv("CHROMA_DB_PATH", "./chroma_db")
    faiss_index_path: str = os.getenv("FAISS_INDEX_PATH", "./faiss_index")
    
    # Embedding Models
    text_embedding_model: str = os.getenv("TEXT_EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    image_embedding_model: str = os.getenv("IMAGE_EMBEDDING_MODEL", "openai/clip-vit-base-patch32")
    multimodal_embedding_model: str = os.getenv("MULTIMODAL_EMBEDDING_MODEL", "sentence-transformers/clip-ViT-B-32")
    
    # API Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    max_file_size_mb: int = int(os.getenv("MAX_FILE_SIZE_MB", "100"))
    
    # Processing Configuration
    batch_size: int = int(os.getenv("BATCH_SIZE", "32"))
    embedding_dimension: int = int(os.getenv("EMBEDDING_DIMENSION", "384"))
    
    # Logging
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Data storage
    data_dir: str = os.getenv("DATA_DIR", "./data")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
