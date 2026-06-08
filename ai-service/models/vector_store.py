import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Tuple
import pickle
import os

class VectorStore:
    """
    Vector store for semantic search using FAISS
    Stores product embeddings for RAG-based recommendations
    """
    
    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        """
        Initialize vector store
        
        Args:
            model_name: Name of the sentence transformer model
        """
        print(f"Loading embedding model: {model_name}")
        self.encoder = SentenceTransformer(model_name)
        self.dimension = self.encoder.get_sentence_embedding_dimension()
        
        # Initialize FAISS index
        self.index = faiss.IndexFlatL2(self.dimension)
        
        # Store product metadata
        self.product_ids = []
        self.product_metadata = {}
        
        print(f"Vector store initialized with dimension: {self.dimension}")
    
    def add_products(self, products: List[Dict]):
        """
        Add products to the vector store
        
        Args:
            products: List of product dictionaries with 'id', 'name', 'description', etc.
        """
        if not products:
            return
        
        # Create text representations for embedding
        texts = []
        for product in products:
            # Combine name, description, and category for better semantic search
            text = f"{product.get('name', '')} {product.get('description', '')} {product.get('category_name', '')}"
            texts.append(text)
            
            # Store metadata
            self.product_ids.append(product['id'])
            self.product_metadata[product['id']] = product
        
        # Generate embeddings
        print(f"Generating embeddings for {len(texts)} products...")
        embeddings = self.encoder.encode(texts, show_progress_bar=True)
        
        # Add to FAISS index
        self.index.add(np.array(embeddings).astype('float32'))
        
        print(f"Added {len(products)} products to vector store. Total: {len(self.product_ids)}")
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Search for similar products using semantic search
        
        Args:
            query: Search query in natural language
            top_k: Number of results to return
            
        Returns:
            List of product dictionaries with similarity scores
        """
        if len(self.product_ids) == 0:
            return []
        
        # Encode query
        query_embedding = self.encoder.encode([query])[0]
        
        # Search in FAISS
        distances, indices = self.index.search(
            np.array([query_embedding]).astype('float32'), 
            min(top_k, len(self.product_ids))
        )
        
        # Prepare results
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx < len(self.product_ids):
                product_id = self.product_ids[idx]
                product = self.product_metadata[product_id].copy()
                product['similarity_score'] = float(1 / (1 + distance))  # Convert distance to similarity
                results.append(product)
        
        return results
    
    def get_similar_products(self, product_id: int, top_k: int = 5) -> List[Dict]:
        """
        Find similar products to a given product
        
        Args:
            product_id: ID of the product to find similar items for
            top_k: Number of similar products to return
            
        Returns:
            List of similar product dictionaries
        """
        if product_id not in self.product_metadata:
            return []
        
        # Get the product's text representation
        product = self.product_metadata[product_id]
        text = f"{product.get('name', '')} {product.get('description', '')} {product.get('category_name', '')}"
        
        # Search for similar products
        results = self.search(text, top_k + 1)  # +1 because the product itself will be in results
        
        # Remove the product itself from results
        results = [r for r in results if r['id'] != product_id][:top_k]
        
        return results
    
    def save(self, path: str):
        """Save vector store to disk"""
        os.makedirs(os.path.dirname(path) if os.path.dirname(path) else '.', exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, f"{path}.index")
        
        # Save metadata
        with open(f"{path}.meta", 'wb') as f:
            pickle.dump({
                'product_ids': self.product_ids,
                'product_metadata': self.product_metadata
            }, f)
        
        print(f"Vector store saved to {path}")
    
    def load(self, path: str):
        """Load vector store from disk"""
        try:
            # Load FAISS index
            self.index = faiss.read_index(f"{path}.index")
            
            # Load metadata
            with open(f"{path}.meta", 'rb') as f:
                data = pickle.load(f)
                self.product_ids = data['product_ids']
                self.product_metadata = data['product_metadata']
            
            print(f"Vector store loaded from {path}. Total products: {len(self.product_ids)}")
            return True
        except Exception as e:
            print(f"Could not load vector store: {e}")
            return False
