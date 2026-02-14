"""API routes for the RAG search engine"""
import time
import uuid
from pathlib import Path
from typing import List
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import JSONResponse
import aiofiles
import numpy as np

from app.models.schemas import (
    IngestResponse, SearchRequest, SearchResponse,
    SearchResult, DocumentsResponse, DocumentInfo
)
from app.api.dependencies import (
    get_vector_store, get_embedding_generator, get_processors
)
from app.vectorstore.manager import VectorStoreManager
from app.embeddings.generator import EmbeddingGenerator
from app.config import settings
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["rag"])


@router.post("/ingest", response_model=IngestResponse)
async def ingest_file(
    file: UploadFile = File(...),
    metadata: str = Form(default="{}"),
    vector_store: VectorStoreManager = Depends(get_vector_store),
    embedding_generator: EmbeddingGenerator = Depends(get_embedding_generator),
    processors: List = Depends(get_processors)
):
    """Ingest a file and create vector embeddings"""
    import json
    
    # Validate file size
    file_size_mb = file.size / (1024 * 1024)
    if file_size_mb > settings.max_file_size_mb:
        raise HTTPException(
            status_code=413,
            detail=f"File size exceeds maximum allowed size of {settings.max_file_size_mb}MB"
        )
    
    # Parse metadata
    try:
        file_metadata = json.loads(metadata) if metadata else {}
    except json.JSONDecodeError:
        file_metadata = {}
    
    # Save uploaded file
    data_dir = Path(settings.data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = data_dir / f"{uuid.uuid4()}_{file.filename}"
    
    async with aiofiles.open(file_path, 'wb') as f:
        content = await file.read()
        await f.write(content)
    
    # Find appropriate processor
    processor = None
    for p in processors:
        if p.can_process(file_path):
            processor = p
            break
    
    if not processor:
        file_path.unlink()  # Clean up
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file_path.suffix}"
        )
    
    try:
        # Process file
        chunks = processor.process(file_path, file_metadata)
        
        if not chunks:
            file_path.unlink()
            raise HTTPException(
                status_code=400,
                detail="No content extracted from file"
            )
        
        # Generate embeddings
        documents = []
        embeddings_list = []
        metadatas = []
        chunk_ids = []
        
        document_id = str(uuid.uuid4())
        
        for chunk in chunks:
            content = chunk["content"]
            content_type = chunk.get("content_type", "text")
            
            # Generate embedding based on content type
            if content_type == "image" and hasattr(chunk.get("metadata", {}), "get"):
                # For images, we'd need the image path - simplified for now
                embedding = embedding_generator.generate_text_embedding(content)
            else:
                embedding = embedding_generator.generate_text_embedding(content)
            
            chunk_id = f"{document_id}_chunk_{len(chunk_ids)}"
            
            chunk_metadata = {
                **chunk.get("metadata", {}),
                "document_id": document_id,
                "chunk_id": chunk_id,
                "content_type": content_type,
                "file_name": file.filename,
                "file_path": str(file_path),
            }
            
            documents.append(content)
            embeddings_list.append(embedding)
            metadatas.append(chunk_metadata)
            chunk_ids.append(chunk_id)
        
        # Add to vector store
        embeddings_array = np.array(embeddings_list)
        vector_store.add_documents(
            embeddings=embeddings_array,
            documents=documents,
            metadatas=metadatas,
            ids=chunk_ids
        )
        
        # Prepare response metadata
        response_metadata = {
            "title": file_metadata.get("title", file.filename),
            "file_type": file_path.suffix,
            "file_size": file.size,
            "created_at": datetime.now(),
            **file_metadata
        }
        
        return IngestResponse(
            document_id=document_id,
            status="success",
            message=f"Successfully ingested {len(chunks)} chunks",
            chunks_processed=len(chunks),
            metadata=response_metadata
        )
    
    except Exception as e:
        file_path.unlink()  # Clean up on error
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")


@router.get("/search", response_model=SearchResponse)
async def search(
    query: str,
    top_k: int = 5,
    min_score: float = 0.0,
    filter_metadata: str = None,
    vector_store: VectorStoreManager = Depends(get_vector_store),
    embedding_generator: EmbeddingGenerator = Depends(get_embedding_generator)
):
    """Search across all documents"""
    import json
    
    if not query or not query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    start_time = time.time()
    
    # Parse filter metadata if provided
    filter_dict = None
    if filter_metadata:
        try:
            filter_dict = json.loads(filter_metadata)
        except json.JSONDecodeError:
            pass
    
    # Generate query embedding
    query_embedding = embedding_generator.generate_text_embedding(query)
    
    # Search vector store
    results = vector_store.search(
        query_embedding=query_embedding,
        top_k=top_k,
        filter_metadata=filter_dict,
        min_score=min_score
    )
    
    # Format results
    search_results = [
        SearchResult(
            document_id=r["metadata"].get("document_id", r["id"]),
            chunk_id=r["id"],
            content=r["document"],
            score=r["score"],
            metadata=r["metadata"]
        )
        for r in results
    ]
    
    search_time_ms = (time.time() - start_time) * 1000
    
    return SearchResponse(
        query=query,
        results=search_results,
        total_results=len(search_results),
        search_time_ms=search_time_ms
    )


@router.get("/documents", response_model=DocumentsResponse)
async def list_documents(
    vector_store: VectorStoreManager = Depends(get_vector_store)
):
    """List all ingested documents"""
    all_docs = vector_store.get_all_documents()
    
    # Group by document_id
    documents_dict = {}
    for doc in all_docs:
        doc_id = doc["metadata"].get("document_id", doc["id"])
        if doc_id not in documents_dict:
            documents_dict[doc_id] = {
                "document_id": doc_id,
                "metadata": {
                    "title": doc["metadata"].get("file_name", "Unknown"),
                    "file_type": doc["metadata"].get("file_type", ""),
                    "file_size": doc["metadata"].get("file_size", 0),
                    "created_at": doc["metadata"].get("created_at"),
                    **{k: v for k, v in doc["metadata"].items() 
                       if k not in ["document_id", "chunk_id", "content_type"]}
                },
                "chunks_count": 0
            }
        documents_dict[doc_id]["chunks_count"] += 1
    
    document_infos = [
        DocumentInfo(
            document_id=info["document_id"],
            metadata=info["metadata"],
            chunks_count=info["chunks_count"],
            created_at=info["metadata"].get("created_at") or datetime.now()
        )
        for info in documents_dict.values()
    ]
    
    return DocumentsResponse(
        documents=document_infos,
        total=len(document_infos)
    )


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    vector_store: VectorStoreManager = Depends(get_vector_store)
):
    """Delete a document and all its chunks"""
    all_docs = vector_store.get_all_documents()
    
    # Find all chunks for this document
    chunks_to_delete = [
        doc["id"] for doc in all_docs
        if doc["metadata"].get("document_id") == document_id
    ]
    
    if not chunks_to_delete:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Delete all chunks
    deleted_count = 0
    for chunk_id in chunks_to_delete:
        if vector_store.delete_document(chunk_id):
            deleted_count += 1
    
    return {
        "status": "success",
        "message": f"Deleted {deleted_count} chunks",
        "document_id": document_id
    }
