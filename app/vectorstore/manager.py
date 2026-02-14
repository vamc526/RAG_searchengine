"""Vector database manager for storing and retrieving embeddings"""
import uuid
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from pathlib import Path
import chromadb
from chromadb.config import Settings as ChromaSettings
import faiss
import pickle

from app.config import settings


class VectorStoreManager:
    """Manage vector database operations"""
    
    def __init__(self):
        self.db_type = settings.vector_db_type
        self.embeddings_dim = settings.embedding_dimension
        
        if self.db_type == "chromadb":
            self._init_chromadb()
        else:
            self._init_faiss()
    
    def _init_chromadb(self):
        """Initialize ChromaDB"""
        Path(settings.chroma_db_path).mkdir(parents=True, exist_ok=True)
        
        self.client = chromadb.PersistentClient(
            path=settings.chroma_db_path,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Create or get collection
        self.collection = self.client.get_or_create_collection(
            name="multimodal_rag",
            metadata={"description": "Multimodal RAG search engine collection"}
        )
        print(f"Initialized ChromaDB at {settings.chroma_db_path}")
    
    def _init_faiss(self):
        """Initialize FAISS"""
        self.index_path = Path(settings.faiss_index_path)
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create FAISS index (L2 distance)
        self.index = faiss.IndexFlatL2(self.embeddings_dim)
        self.metadata_store = {}  # Store metadata separately
        self.id_to_index = {}  # Map document IDs to FAISS indices
        self.index_to_id = {}  # Reverse mapping
        
        # Load existing index if it exists
        if self.index_path.exists():
            self._load_faiss_index()
        
        print(f"Initialized FAISS index")
    
    def add_documents(
        self,
        embeddings: np.ndarray,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: Optional[List[str]] = None
    ) -> List[str]:
        """Add documents to the vector store"""
        if len(embeddings) == 0:
            return []
        
        if ids is None:
            ids = [str(uuid.uuid4()) for _ in range(len(embeddings))]
        
        if self.db_type == "chromadb":
            return self._add_to_chromadb(embeddings, documents, metadatas, ids)
        else:
            return self._add_to_faiss(embeddings, documents, metadatas, ids)
    
    def _add_to_chromadb(
        self,
        embeddings: np.ndarray,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> List[str]:
        """Add documents to ChromaDB"""
        # Convert numpy array to list of lists
        embeddings_list = embeddings.tolist()
        
        self.collection.add(
            embeddings=embeddings_list,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        return ids
    
    def _add_to_faiss(
        self,
        embeddings: np.ndarray,
        documents: List[str],
        metadatas: List[Dict[str, Any]],
        ids: List[str]
    ) -> List[str]:
        """Add documents to FAISS"""
        # Ensure embeddings are float32
        embeddings = embeddings.astype('float32')
        
        # Add to FAISS index
        start_idx = self.index.ntotal
        self.index.add(embeddings)
        
        # Store metadata
        for i, (doc_id, doc, metadata) in enumerate(zip(ids, documents, metadatas)):
            idx = start_idx + i
            self.id_to_index[doc_id] = idx
            self.index_to_id[idx] = doc_id
            self.metadata_store[doc_id] = {
                "document": doc,
                "metadata": metadata
            }
        
        # Save index
        self._save_faiss_index()
        
        return ids
    
    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5,
        filter_metadata: Optional[Dict[str, Any]] = None,
        min_score: float = 0.0
    ) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        if self.db_type == "chromadb":
            return self._search_chromadb(query_embedding, top_k, filter_metadata, min_score)
        else:
            return self._search_faiss(query_embedding, top_k, filter_metadata, min_score)
    
    def _search_chromadb(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        filter_metadata: Optional[Dict[str, Any]],
        min_score: float
    ) -> List[Dict[str, Any]]:
        """Search in ChromaDB"""
        # Convert to list
        query_embedding_list = query_embedding.tolist()
        
        # Build where clause for filtering
        where = filter_metadata if filter_metadata else None
        
        results = self.collection.query(
            query_embeddings=[query_embedding_list],
            n_results=top_k,
            where=where
        )
        
        # Format results
        formatted_results = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                # ChromaDB returns distances, convert to similarity scores
                distance = results['distances'][0][i]
                score = 1.0 / (1.0 + distance)  # Convert distance to similarity
                
                if score >= min_score:
                    formatted_results.append({
                        "id": results['ids'][0][i],
                        "document": results['documents'][0][i],
                        "metadata": results['metadatas'][0][i],
                        "score": float(score)
                    })
        
        return formatted_results
    
    def _search_faiss(
        self,
        query_embedding: np.ndarray,
        top_k: int,
        filter_metadata: Optional[Dict[str, Any]],
        min_score: float
    ) -> List[Dict[str, Any]]:
        """Search in FAISS"""
        # Ensure query is float32 and reshape
        query_embedding = query_embedding.astype('float32').reshape(1, -1)
        
        # Search
        distances, indices = self.index.search(query_embedding, top_k)
        
        results = []
        for distance, idx in zip(distances[0], indices[0]):
            if idx == -1:  # Invalid index
                continue
            
            doc_id = self.index_to_id.get(idx)
            if doc_id and doc_id in self.metadata_store:
                # Convert distance to similarity score
                score = 1.0 / (1.0 + float(distance))
                
                if score >= min_score:
                    # Apply metadata filter if provided
                    if filter_metadata:
                        metadata = self.metadata_store[doc_id]["metadata"]
                        if not all(metadata.get(k) == v for k, v in filter_metadata.items()):
                            continue
                    
                    results.append({
                        "id": doc_id,
                        "document": self.metadata_store[doc_id]["document"],
                        "metadata": self.metadata_store[doc_id]["metadata"],
                        "score": score
                    })
        
        return results
    
    def delete_document(self, document_id: str) -> bool:
        """Delete a document from the vector store"""
        if self.db_type == "chromadb":
            try:
                self.collection.delete(ids=[document_id])
                return True
            except Exception as e:
                print(f"Error deleting from ChromaDB: {e}")
                return False
        else:
            # FAISS doesn't support deletion easily, mark as deleted in metadata
            if document_id in self.metadata_store:
                self.metadata_store[document_id]["deleted"] = True
                self._save_faiss_index()
                return True
            return False
    
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Get all documents from the vector store"""
        if self.db_type == "chromadb":
            results = self.collection.get()
            documents = []
            for i in range(len(results['ids'])):
                documents.append({
                    "id": results['ids'][i],
                    "document": results['documents'][i],
                    "metadata": results['metadatas'][i]
                })
            return documents
        else:
            documents = []
            for doc_id, data in self.metadata_store.items():
                if not data.get("deleted", False):
                    documents.append({
                        "id": doc_id,
                        "document": data["document"],
                        "metadata": data["metadata"]
                    })
            return documents
    
    def _save_faiss_index(self):
        """Save FAISS index to disk"""
        faiss.write_index(self.index, str(self.index_path))
        
        # Save metadata
        metadata_path = self.index_path.with_suffix('.pkl')
        with open(metadata_path, 'wb') as f:
            pickle.dump({
                "metadata_store": self.metadata_store,
                "id_to_index": self.id_to_index,
                "index_to_id": self.index_to_id
            }, f)
    
    def _load_faiss_index(self):
        """Load FAISS index from disk"""
        self.index = faiss.read_index(str(self.index_path))
        
        # Load metadata
        metadata_path = self.index_path.with_suffix('.pkl')
        if metadata_path.exists():
            with open(metadata_path, 'rb') as f:
                data = pickle.load(f)
                self.metadata_store = data.get("metadata_store", {})
                self.id_to_index = data.get("id_to_index", {})
                self.index_to_id = data.get("index_to_id", {})
