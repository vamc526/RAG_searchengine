# Troubleshooting Guide

## Common Errors and Solutions

### 1. ModuleNotFoundError: No module named 'pydantic_settings'

**Error:**
```
ModuleNotFoundError: No module named 'pydantic_settings'
```

**Solution:**
```bash
# Make sure you're in a virtual environment
source venv/bin/activate  # or: venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. ModuleNotFoundError: No module named 'app'

**Error:**
```
ModuleNotFoundError: No module named 'app'
```

**Solution:**
Make sure you're running from the project root directory:
```bash
cd /path/to/Learnings
uvicorn app.main:app --reload
```

### 3. CLIP Import Error

**Error:**
```
ModuleNotFoundError: No module named 'clip'
```

**Solution:**
CLIP is optional. Install it if you need image embeddings:
```bash
pip install git+https://github.com/openai/CLIP.git
# OR
pip install clip-by-openai
```

The system will fallback to text embeddings if CLIP is not available.

### 4. ChromaDB/FAISS Import Errors

**Error:**
```
ImportError: cannot import name 'PersistentClient' from 'chromadb'
```

**Solution:**
Update ChromaDB:
```bash
pip install --upgrade chromadb
```

### 5. Tesseract OCR Not Found

**Error:**
```
TesseractNotFoundError: tesseract is not installed
```

**Solution:**
Install Tesseract OCR:
- macOS: `brew install tesseract`
- Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
- Windows: Download from [GitHub](https://github.com/UB-Mannheim/tesseract/wiki)

### 6. FFmpeg Not Found (for video processing)

**Error:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'ffmpeg'
```

**Solution:**
Install FFmpeg:
- macOS: `brew install ffmpeg`
- Ubuntu/Debian: `sudo apt-get install ffmpeg`
- Windows: Download from [ffmpeg.org](https://ffmpeg.org/download.html)

### 7. Out of Memory Errors

**Error:**
```
RuntimeError: CUDA out of memory
```

**Solution:**
- Reduce batch size in `.env`: `BATCH_SIZE=16` or `BATCH_SIZE=8`
- Use CPU instead of GPU: The system will automatically use CPU if CUDA is not available
- Process files in smaller batches

### 8. Port Already in Use

**Error:**
```
Address already in use
```

**Solution:**
```bash
# Use a different port
uvicorn app.main:app --reload --port 8001

# Or kill the process using port 8000
lsof -ti:8000 | xargs kill -9  # macOS/Linux
```

### 9. Vector Store Initialization Error

**Error:**
```
Error initializing ChromaDB/FAISS
```

**Solution:**
- Check file permissions on `chroma_db/` or `faiss_index/` directories
- Delete the directories and let them be recreated:
  ```bash
  rm -rf chroma_db faiss_index
  ```

### 10. Model Download Errors

**Error:**
```
ConnectionError: Failed to download model
```

**Solution:**
- Check internet connection
- Models are downloaded on first use (can be large, ~500MB-1GB)
- You can pre-download models:
  ```python
  from sentence_transformers import SentenceTransformer
  SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
  ```

## Quick Diagnostic

Run the test script to check for issues:
```bash
python3 test_imports.py
```

## Getting Help

1. Check that all dependencies are installed: `pip list`
2. Verify virtual environment is activated: `which python` should show venv path
3. Check Python version: `python --version` (requires Python 3.8+)
4. Review error logs for specific module issues
