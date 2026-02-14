"""Text file processor"""
from pathlib import Path
from typing import List, Dict, Any
import docx
from openpyxl import load_workbook

from .base import BaseProcessor


class TextProcessor(BaseProcessor):
    """Processor for text files"""
    
    def __init__(self):
        super().__init__()
        self.supported_extensions = [
            '.txt', '.md', '.csv', '.json', '.xml', '.html', '.docx', '.xlsx', '.xls'
        ]
    
    def can_process(self, file_path: Path) -> bool:
        """Check if file is a supported text format"""
        return file_path.suffix.lower() in self.supported_extensions
    
    def process(self, file_path: Path, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Process text file based on extension"""
        chunks = []
        base_metadata = self.extract_metadata(file_path)
        if metadata:
            base_metadata.update(metadata)
        
        extension = file_path.suffix.lower()
        
        try:
            if extension == '.docx':
                chunks = self._process_docx(file_path, base_metadata)
            elif extension in ['.xlsx', '.xls']:
                chunks = self._process_excel(file_path, base_metadata)
            elif extension == '.csv':
                chunks = self._process_csv(file_path, base_metadata)
            elif extension == '.json':
                chunks = self._process_json(file_path, base_metadata)
            else:
                chunks = self._process_plain_text(file_path, base_metadata)
        
        except Exception as e:
            raise Exception(f"Failed to process text file: {str(e)}")
        
        return chunks
    
    def _process_plain_text(self, file_path: Path, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process plain text files"""
        chunks = []
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split into chunks (simple paragraph-based splitting)
            paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
            
            for i, paragraph in enumerate(paragraphs):
                chunk_metadata = {
                    **metadata,
                    "chunk_index": i + 1,
                    "chunk_type": "text"
                }
                chunks.append(self._create_chunk(
                    content=paragraph,
                    metadata=chunk_metadata,
                    content_type="text"
                ))
        
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                content = f.read()
            chunks.append(self._create_chunk(
                content=content,
                metadata={**metadata, "chunk_type": "text"},
                content_type="text"
            ))
        
        return chunks
    
    def _process_docx(self, file_path: Path, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process DOCX files"""
        chunks = []
        doc = docx.Document(file_path)
        
        for i, paragraph in enumerate(doc.paragraphs):
            if paragraph.text.strip():
                chunk_metadata = {
                    **metadata,
                    "paragraph_index": i + 1,
                    "chunk_type": "docx"
                }
                chunks.append(self._create_chunk(
                    content=paragraph.text,
                    metadata=chunk_metadata,
                    content_type="text"
                ))
        
        return chunks
    
    def _process_excel(self, file_path: Path, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process Excel files"""
        chunks = []
        workbook = load_workbook(file_path, data_only=True)
        
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            rows_data = []
            
            for row in sheet.iter_rows(values_only=True):
                row_text = ' | '.join([str(cell) if cell is not None else '' for cell in row])
                if row_text.strip():
                    rows_data.append(row_text)
            
            if rows_data:
                content = '\n'.join(rows_data)
                chunk_metadata = {
                    **metadata,
                    "sheet_name": sheet_name,
                    "chunk_type": "excel"
                }
                chunks.append(self._create_chunk(
                    content=content,
                    metadata=chunk_metadata,
                    content_type="text"
                ))
        
        return chunks
    
    def _process_csv(self, file_path: Path, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process CSV files"""
        import csv
        chunks = []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            rows = []
            for row in reader:
                rows.append(' | '.join(row))
        
        content = '\n'.join(rows)
        chunk_metadata = {
            **metadata,
            "chunk_type": "csv"
        }
        chunks.append(self._create_chunk(
            content=content,
            metadata=chunk_metadata,
            content_type="text"
        ))
        
        return chunks
    
    def _process_json(self, file_path: Path, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Process JSON files"""
        import json
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Convert JSON to readable text
        content = json.dumps(data, indent=2)
        chunk_metadata = {
            **metadata,
            "chunk_type": "json"
        }
        
        return [self._create_chunk(
            content=content,
            metadata=chunk_metadata,
            content_type="text"
        )]
