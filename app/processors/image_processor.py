"""Image file processor"""
from pathlib import Path
from typing import List, Dict, Any
from PIL import Image
import pytesseract

from .base import BaseProcessor


class ImageProcessor(BaseProcessor):
    """Processor for image files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']
    
    def can_process(self, file_path: Path) -> bool:
        """Check if file is an image"""
        return file_path.suffix.lower() in self.supported_extensions
    
    def process(self, file_path: Path, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Process image file and extract text via OCR"""
        chunks = []
        base_metadata = self.extract_metadata(file_path)
        if metadata:
            base_metadata.update(metadata)
        
        try:
            # Open and process image
            image = Image.open(file_path)
            
            # Extract text using OCR
            ocr_text = pytesseract.image_to_string(image)
            
            # Get image metadata
            image_metadata = {
                **base_metadata,
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "mode": image.mode,
                "chunk_type": "image"
            }
            
            # Create chunk with OCR text
            if ocr_text.strip():
                chunks.append(self._create_chunk(
                    content=ocr_text,
                    metadata=image_metadata,
                    content_type="image"
                ))
            else:
                # If no text found, create a description chunk
                chunks.append(self._create_chunk(
                    content=f"Image file: {file_path.name} ({image.width}x{image.height}, {image.format})",
                    metadata=image_metadata,
                    content_type="image"
                ))
        
        except Exception as e:
            raise Exception(f"Failed to process image: {str(e)}")
        
        return chunks
