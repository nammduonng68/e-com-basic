from typing import List, Dict
from models import LSTMModelManager, VectorStore, KnowledgeGraph, Neo4jKnowledgeGraph
from .product_service import ProductServiceClient
from .order_service import OrderServiceClient
from config import settings

class RecommendationService:
    """
    Hybrid recommendation service combining:
    - LSTM for sequence-based recommendations
    - Knowledge Graph for relationship-based recommendations  
    - Vector Store for content-based recommendations
    """
    
    def __init__(self):
        self.lstm_model = LSTMModelManager()
        self.vector_store = VectorStore()
        
        # Use Neo4j if enabled, otherwise fallback to in-memory
        if settings.USE_NEO4J:
            print("Using Neo4j Knowledge Graph")
            self.knowledge_graph = Neo4jKnowledgeGraph(
                uri=settings.NEO4J_URI,
                user=settings.NEO4J_USER,
                password=settings.NEO4J_PASSWORD
            )
        else:
            print("Using in-memory Knowledge Graph")
            self.knowledge_graph = KnowledgeGraph()
        
        self.product_client = ProductServiceClient()
        self.order_client = OrderServiceClient()
        
        # Weights for hybrid scoring
        self.weights = {
            'lstm': 0.3,
            'graph': 0.4,
            'content': 0.3
        }
    
    def initialize(self):
        """Initialize the recommendation system with data"""
        print("Initializing recommendation system...")
        
        # Load products into vector store
        products = self.product_client.get_all_products()
        if products:
            self.vector_store.add_products(products)
            print(f"Loaded {len(products)} products into vector store")
        
        # Build knowledge graph from orders
        orders = self.order_client.get_all_orders()
        if orders:
            self.knowledge_graph.build_from_orders(orders)
            print(f"Built knowledge graph from {len(orders)} orders")
            print(f"Graph stats: {self.knowledge_graph.get_stats()}")
        
        print("Recommendation system initialized successfully")
    
    def get_recommendations(
        self, 
        user_id: int = None,
        product_id: int = None,
        context: str = 'general',
        top_k: int = 5
    ) -> List[Dict]:
        """
        Get hybrid recommendations
        
        Args:
            user_id: User ID for personalized recommendations
            product_id: Product ID for similar product recommendations
            context: Context for recommendations ('cart', 'product_page', 'general')
            top_k: Number of recommendations
            
        Returns:
            List of recommended products with scores
        """
        recommendations = {}
        
        # 1. LSTM-based recommendations (if user_id provided)
        if user_id:
            user_orders = self.order_client.get_user_orders(user_id)
            user_history = []
            for order in user_orders:
                for item in order.get('items', []):
                    user_history.append(item.get('product_id'))
            
            if user_history:
                lstm_recs = self.lstm_model.get_recommendations(user_history, top_k * 2)
                for pid in lstm_recs:
                    recommendations[pid] = recommendations.get(pid, 0) + self.weights['lstm']
        
        # 2. Knowledge Graph recommendations
        if user_id:
            graph_recs = self.knowledge_graph.get_recommendations_for_user(user_id, top_k * 2)
            for pid in graph_recs:
                recommendations[pid] = recommendations.get(pid, 0) + self.weights['graph']
        
        if product_id:
            # Get similar products from graph
            similar_recs = self.knowledge_graph.get_similar_products(product_id, top_k * 2)
            for pid in similar_recs:
                recommendations[pid] = recommendations.get(pid, 0) + self.weights['graph']
            
            # Get frequently bought together
            bought_together = self.knowledge_graph.get_frequently_bought_together(product_id, top_k)
            for item in bought_together:
                pid = item['product_id']
                recommendations[pid] = recommendations.get(pid, 0) + self.weights['graph'] * 0.5
        
        # 3. Content-based recommendations (vector similarity)
        if product_id:
            similar_products = self.vector_store.get_similar_products(product_id, top_k * 2)
            for product in similar_products:
                pid = product['id']
                score = product.get('similarity_score', 0)
                recommendations[pid] = recommendations.get(pid, 0) + self.weights['content'] * score
        
        # Sort by score and get top-k
        sorted_recs = sorted(recommendations.items(), key=lambda x: x[1], reverse=True)[:top_k]
        product_ids = [pid for pid, score in sorted_recs]
        
        # Fetch full product details
        products = self.product_client.get_products_by_ids(product_ids)
        
        # Add recommendation scores
        for product in products:
            product['recommendation_score'] = recommendations.get(product['id'], 0)
        
        return products
    
    def get_similar_products(self, product_id: int, top_k: int = 5) -> List[Dict]:
        """
        Get similar products using vector similarity
        
        Args:
            product_id: Product ID
            top_k: Number of similar products
            
        Returns:
            List of similar products
        """
        return self.vector_store.get_similar_products(product_id, top_k)
    
    def get_trending_products(self, top_k: int = 10) -> List[Dict]:
        """
        Get trending products based on purchase frequency
        
        Args:
            top_k: Number of products
            
        Returns:
            List of trending products
        """
        # In a real system, this would analyze recent orders
        # For now, return random popular products
        products = self.product_client.get_all_products()
        return products[:top_k] if products else []
