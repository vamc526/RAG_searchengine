<<<<<<< HEAD
# Multimodal RAG Search Engine

A powerful Retrieval-Augmented Generation (RAG) system that supports multiple file types and provides low-latency semantic search capabilities.

## Features

- **Multimodal Support**: Process PDFs, images, text files, audio, video, and more
- **Vector Embeddings**: Convert all content types to vector embeddings for semantic search
- **FastAPI Backend**: RESTful API for data ingestion and retrieval
- **Low-Latency Search**: Optimized vector similarity search using ChromaDB/FAISS
- **Scalable Architecture**: Modular design for easy extension

## Project Structure

```
.
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── config.py               # Configuration management
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py          # Pydantic models
│   ├── processors/
│   │   ├── __init__.py
│   │   ├── base.py             # Base processor interface
│   │   ├── pdf_processor.py
│   │   ├── image_processor.py
│   │   ├── text_processor.py
│   │   ├── audio_processor.py
│   │   └── video_processor.py
│   ├── embeddings/
│   │   ├── __init__.py
│   │   └── generator.py        # Embedding generation
│   ├── vectorstore/
│   │   ├── __init__.py
│   │   └── manager.py          # Vector database management
│   └── api/
│       ├── __init__.py
│       ├── routes.py           # API endpoints
│       └── dependencies.py
├── data/                       # Uploaded files storage
├── .env.example
├── requirements.txt
└── README.md
```

## Installation

### Option 1: Using the setup script (Recommended)

```bash
chmod +x setup.sh
./setup.sh
source venv/bin/activate
uvicorn app.main:app --reload
```

### Option 2: Manual setup

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your preferred settings
```

4. Create necessary directories:
```bash
mkdir -p data chroma_db faiss_index
```

5. Run the application:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`
API documentation (Swagger UI) at `http://localhost:8000/docs`

## API Endpoints

- `POST /api/v1/ingest` - Upload and process files
- `GET /api/v1/search` - Search across all documents
- `GET /api/v1/documents` - List all ingested documents
- `DELETE /api/v1/documents/{doc_id}` - Delete a document

## Usage

### Ingest a file:
```bash
curl -X POST "http://localhost:8000/api/v1/ingest" \
  -F "file=@document.pdf" \
  -F "metadata={\"title\": \"My Document\"}"
```

### Search:
```bash
curl -X GET "http://localhost:8000/api/v1/search?query=your+search+query&top_k=5"
```

## System Dependencies

Some features require system-level dependencies:

- **Tesseract OCR** (for image and PDF text extraction):
  - macOS: `brew install tesseract`
  - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
  - Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

- **FFmpeg** (for video processing):
  - macOS: `brew install ffmpeg`
  - Ubuntu/Debian: `sudo apt-get install ffmpeg`
  - Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

- **Poppler** (for PDF image extraction):
  - macOS: `brew install poppler`
  - Ubuntu/Debian: `sudo apt-get install poppler-utils`
  - Windows: Download from [poppler](http://blog.alivate.com.au/poppler-windows/)

## Technologies

- **FastAPI**: Modern Python web framework
- **ChromaDB/FAISS**: Vector database for similarity search
- **Sentence Transformers**: Text embeddings
- **CLIP**: Multimodal embeddings for images
- **PyTorch**: Deep learning framework
- **Pillow**: Image processing
- **PyPDF2**: PDF text extraction
- **MoviePy**: Video processing
- **Librosa**: Audio processing
=======
# RAG_searchengine
>>>>>>> 84fb6da85ffbc8326a4875517fd9c12e4f94a538
