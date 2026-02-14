"""PDF file processor"""
from pathlib import Path
from typing import List, Dict, Any
import PyPDF2
from pdf2image import convert_from_path
import pytesseract
from PIL import Image
import io

from .base import BaseProcessor


class PDFProcessor(BaseProcessor):
    """Processor for PDF files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = ['.pdf']
    
    def can_process(self, file_path: Path) -> bool:
        """Check if file is a PDF"""
        return file_path.suffix.lower() == '.pdf'
    
    def process(self, file_path: Path, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Process PDF file and extract text and images"""
        chunks = []
        base_metadata = self.extract_metadata(file_path)
        if metadata:
            base_metadata.update(metadata)
        
        try:
            # Extract text from PDF
            text_chunks = self._extract_text(file_path)
            for i, text in enumerate(text_chunks):
                if text.strip():
                    chunk_metadata = {
                        **base_metadata,
                        "page_number": i + 1,
                        "chunk_type": "text"
                    }
                    chunks.append(self._create_chunk(
                        content=text,
                        metadata=chunk_metadata,
                        content_type="text"
                    ))
            
            # Extract images from PDF
            image_chunks = self._extract_images(file_path)
            for i, image_data in enumerate(image_chunks):
                chunk_metadata = {
                    **base_metadata,
                    "image_index": i + 1,
                    "chunk_type": "image"
                }
                chunks.append(self._create_chunk(
                    content=image_data["description"],
                    metadata={**chunk_metadata, **image_data.get("metadata", {})},
                    content_type="image"
                ))
        
        except Exception as e:
            # Fallback: try OCR on entire PDF
            try:
                images = convert_from_path(str(file_path))
                for i, image in enumerate(images):
                    text = pytesseract.image_to_string(image)
                    if text.strip():
                        chunk_metadata = {
                            **base_metadata,
                            "page_number": i + 1,
                            "chunk_type": "ocr_text"
                        }
                        chunks.append(self._create_chunk(
                            content=text,
                            metadata=chunk_metadata,
                            content_type="text"
                        ))
            except Exception as ocr_error:
                raise Exception(f"Failed to process PDF: {str(e)}, OCR fallback also failed: {str(ocr_error)}")
        
        return chunks
    
    def _extract_text(self, file_path: Path) -> List[str]:
        """Extract text from PDF pages"""
        text_chunks = []
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text = page.extract_text()
                    if text.strip():
                        text_chunks.append(text)
        except Exception as e:
            print(f"Error extracting text from PDF: {e}")
        return text_chunks
    
    def _extract_images(self, file_path: Path) -> List[Dict[str, Any]]:
        """Extract images from PDF and convert to text descriptions"""
        image_chunks = []
        try:
            images = convert_from_path(str(file_path))
            for i, image in enumerate(images):
                # Use OCR to get text from images
                ocr_text = pytesseract.image_to_string(image)
                image_chunks.append({
                    "description": f"Image from page {i+1}: {ocr_text[:500]}",  # Limit description length
                    "metadata": {
                        "image_width": image.width,
                        "image_height": image.height,
                    }
                })
        except Exception as e:
            print(f"Error extracting images from PDF: {e}")
        return image_chunks
