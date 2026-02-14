# Quick Start Guide

## 1. Setup (5 minutes)

```bash
# Run setup script
./setup.sh

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

## 2. Start the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at:
- API: http://localhost:8000
- Docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## 3. Test the API

### Using curl:

**Ingest a file:**
```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
  -F "file=@your_document.pdf" \
  -F 'metadata={"title": "My Document"}'
```

**Search:**
```bash
curl "http://localhost:8000/api/v1/search?query=your+search+query&top_k=5"
```

**List documents:**
```bash
curl "http://localhost:8000/api/v1/documents"
```

### Using Python:

```python
import requests

# Ingest
with open("document.pdf", "rb") as f:
    response = requests.post(
        "http://localhost:8000/api/v1/ingest",
        files={"file": f},
        data={"metadata": '{"title": "Test"}'}
    )
    print(response.json())

# Search
response = requests.get(
    "http://localhost:8000/api/v1/search",
    params={"query": "your query", "top_k": 5}
)
print(response.json())
```

## 4. Supported File Types

- **Documents**: PDF, DOCX, TXT, MD, CSV, JSON, XML, HTML
- **Images**: JPG, PNG, GIF, BMP, TIFF, WEBP
- **Audio**: MP3, WAV, FLAC, OGG, M4A, AAC
- **Video**: MP4, AVI, MOV, MKV, FLV, WMV
- **Spreadsheets**: XLSX, XLS

## 5. Architecture Overview

```
User Upload → File Processor → Text Extraction → Embedding Generation → Vector Store
                                                                    ↓
User Query → Embedding Generation → Vector Search → Results
```

## Troubleshooting

1. **Import errors**: Make sure virtual environment is activated
2. **OCR not working**: Install Tesseract OCR (see README)
3. **Video processing fails**: Install FFmpeg (see README)
4. **Out of memory**: Reduce batch_size in .env file
5. **Slow search**: Consider using FAISS instead of ChromaDB for larger datasets
