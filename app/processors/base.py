"""Base processor interface for all file types"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Tuple
from pathlib import Path


class BaseProcessor(ABC):
    """Base class for all file processors"""
    
    def __init__(self):
        self.supported_extensions = []
    
    @abstractmethod
    def can_process(self, file_path: Path) -> bool:
        """Check if this processor can handle the file"""
        pass
    
    @abstractmethod
    def process(self, file_path: Path, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Process the file and return chunks with metadata
        
        Returns:
            List of dictionaries with keys:
            - content: str (text representation)
            - metadata: dict (chunk-specific metadata)
            - content_type: str (text, image, audio, etc.)
        """
        pass
    
    def extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        """Extract basic metadata from file"""
        stat = file_path.stat()
        return {
            "file_name": file_path.name,
            "file_size": stat.st_size,
            "file_type": file_path.suffix.lower(),
        }
    
    def _create_chunk(self, content: str, metadata: Dict[str, Any] = None, content_type: str = "text") -> Dict[str, Any]:
        """Create a standardized chunk dictionary"""
        return {
            "content": content,
            "metadata": metadata or {},
            "content_type": content_type,
        }
