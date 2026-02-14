"""Embedding generator for multimodal content"""
import numpy as np
from typing import List, Union, Optional
import torch
from sentence_transformers import SentenceTransformer
from PIL import Image

from app.config import settings

# Try to import CLIP, but make it optional
try:
    import clip
    CLIP_AVAILABLE = True
except ImportError:
    CLIP_AVAILABLE = False
    print("Warning: CLIP not available. Image embeddings will use text embeddings as fallback.")


class EmbeddingGenerator:
    """Generate embeddings for different content types"""
    
    def __init__(self):
        self.text_model = None
        self.image_model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_models()
    
    def _load_models(self):
        """Load embedding models"""
        try:
            # Load text embedding model
            self.text_model = SentenceTransformer(settings.text_embedding_model)
            self.text_model.to(self.device)
            
            # Load CLIP model for images (if available)
            if CLIP_AVAILABLE:
                try:
                    self.image_model, self.preprocess = clip.load("ViT-B/32", device=self.device)
                    print(f"Loaded CLIP model for image embeddings")
                except Exception as clip_error:
                    print(f"Warning: Could not load CLIP model: {clip_error}")
                    self.image_model = None
                    self.preprocess = None
            else:
                self.image_model = None
                self.preprocess = None
            
            print(f"Loaded text embedding model on device: {self.device}")
        except Exception as e:
            print(f"Error loading models: {e}")
            raise
    
    def generate_text_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text content"""
        if not text or not text.strip():
            # Return zero vector if text is empty
            return np.zeros(self.text_model.get_sentence_embedding_dimension())
        
        embedding = self.text_model.encode(text, convert_to_numpy=True)
        return embedding
    
    def generate_image_embedding(self, image_path: str) -> np.ndarray:
        """Generate embedding for image content"""
        if not CLIP_AVAILABLE or self.image_model is None:
            # Fallback: use text embedding of image description
            # In a real scenario, you might want to use OCR text or metadata
            return self.generate_text_embedding(f"Image file: {image_path}")
        
        try:
            image = Image.open(image_path)
            image_tensor = self.preprocess(image).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                image_features = self.image_model.encode_image(image_tensor)
                embedding = image_features.cpu().numpy().flatten()
            
            return embedding
        except Exception as e:
            print(f"Error generating image embedding: {e}")
            # Fallback to text embedding
            return self.generate_text_embedding(f"Image file: {image_path}")
    
    def generate_embeddings_batch(self, texts: List[str]) -> np.ndarray:
        """Generate embeddings for a batch of texts"""
        if not texts:
            return np.array([])
        
        embeddings = self.text_model.encode(texts, convert_to_numpy=True, batch_size=settings.batch_size)
        return embeddings
    
    def get_embedding_dimension(self, content_type: str = "text") -> int:
        """Get the dimension of embeddings for a content type"""
        if content_type == "image":
            return 512  # CLIP ViT-B/32 dimension
        else:
            return self.text_model.get_sentence_embedding_dimension()
