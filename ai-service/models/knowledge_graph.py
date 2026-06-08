from typing import List, Dict, Set
from collections import defaultdict
import json

class KnowledgeGraph:
    """
    Simple in-memory knowledge graph for product relationships
    Simulates Neo4j-like graph database functionality
    """
    
    def __init__(self):
        """Initialize knowledge graph"""
        # Store relationships as adjacency lists
        self.user_bought = defaultdict(set)  # user_id -> set of product_ids
        self.user_viewed = defaultdict(set)  # user_id -> set of product_ids
        self.product_similar = defaultdict(set)  # product_id -> set of similar product_ids
        self.bought_together = defaultdict(lambda: defaultdict(int))  # product_id -> {product_id: count}
        
        print("Knowledge graph initialized")
    
    def add_user_interaction(self, user_id: int, product_id: int, action: str):
        """
        Add user interaction to the graph
        
        Args:
            user_id: User ID
            product_id: Product ID
            action: Type of interaction ('view', 'buy', 'cart')
        """
        if action == 'buy':
            self.user_bought[user_id].add(product_id)
        elif action in ['view', 'cart']:
            self.user_viewed[user_id].add(product_id)
    
    def add_similar_products(self, product_id: int, similar_ids: List[int]):
        """
        Add similar product relationships
        
        Args:
            product_id: Product ID
            similar_ids: List of similar product IDs
        """
        self.product_similar[product_id].update(similar_ids)
        
        # Add reverse relationships
        for similar_id in similar_ids:
            self.product_similar[similar_id].add(product_id)
    
    def add_bought_together(self, product_id1: int, product_id2: int):
        """
        Record that two products were bought together
        
        Args:
            product_id1: First product ID
            product_id2: Second product ID
        """
        self.bought_together[product_id1][product_id2] += 1
        self.bought_together[product_id2][product_id1] += 1
    
    def get_recommendations_for_user(self, user_id: int, top_k: int = 5) -> List[int]:
        """
        Get product recommendations for a user based on graph relationships
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            
        Returns:
            List of recommended product IDs
        """
        recommendations = set()
        
        # Get products user has bought
        bought_products = self.user_bought.get(user_id, set())
        
        # Find similar products to what user bought
        for product_id in bought_products:
            similar = self.product_similar.get(product_id, set())
            recommendations.update(similar)
        
        # Find products bought together with user's purchases
        for product_id in bought_products:
            bought_with = self.bought_together.get(product_id, {})
            recommendations.update(bought_with.keys())
        
        # Remove products user already bought
        recommendations -= bought_products
        
        # Convert to list and limit
        return list(recommendations)[:top_k]
    
    def get_similar_products(self, product_id: int, top_k: int = 5) -> List[int]:
        """
        Get similar products to a given product
        
        Args:
            product_id: Product ID
            top_k: Number of similar products
            
        Returns:
            List of similar product IDs
        """
        similar = self.product_similar.get(product_id, set())
        return list(similar)[:top_k]
    
    def get_frequently_bought_together(self, product_id: int, top_k: int = 5) -> List[Dict]:
        """
        Get products frequently bought together with given product
        
        Args:
            product_id: Product ID
            top_k: Number of products to return
            
        Returns:
            List of dicts with 'product_id' and 'count'
        """
        bought_with = self.bought_together.get(product_id, {})
        
        # Sort by count
        sorted_products = sorted(
            bought_with.items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:top_k]
        
        return [
            {'product_id': pid, 'count': count} 
            for pid, count in sorted_products
        ]
    
    def build_from_orders(self, orders: List[Dict]):
        """
        Build graph relationships from order history
        
        Args:
            orders: List of order dictionaries with 'user_id' and 'items'
        """
        for order in orders:
            user_id = order.get('user_id')
            items = order.get('items', [])
            
            # Add user-product relationships
            for item in items:
                product_id = item.get('product_id')
                if product_id:
                    self.add_user_interaction(user_id, product_id, 'buy')
            
            # Add bought-together relationships
            product_ids = [item.get('product_id') for item in items if item.get('product_id')]
            for i, pid1 in enumerate(product_ids):
                for pid2 in product_ids[i+1:]:
                    self.add_bought_together(pid1, pid2)
        
        print(f"Built knowledge graph from {len(orders)} orders")
    
    def get_stats(self) -> Dict:
        """Get statistics about the knowledge graph"""
        return {
            'total_users': len(self.user_bought),
            'total_user_interactions': sum(len(products) for products in self.user_bought.values()),
            'total_similar_relationships': sum(len(similar) for similar in self.product_similar.values()) // 2,
            'total_bought_together': sum(len(products) for products in self.bought_together.values()) // 2
        }
    
    def save(self, path: str):
        """Save knowledge graph to file"""
        data = {
            'user_bought': {k: list(v) for k, v in self.user_bought.items()},
            'user_viewed': {k: list(v) for k, v in self.user_viewed.items()},
            'product_similar': {k: list(v) for k, v in self.product_similar.items()},
            'bought_together': {k: dict(v) for k, v in self.bought_together.items()}
        }
        
        with open(path, 'w') as f:
            json.dump(data, f)
        
        print(f"Knowledge graph saved to {path}")
    
    def load(self, path: str):
        """Load knowledge graph from file"""
        try:
            with open(path, 'r') as f:
                data = json.load(f)
            
            self.user_bought = defaultdict(set, {int(k): set(v) for k, v in data['user_bought'].items()})
            self.user_viewed = defaultdict(set, {int(k): set(v) for k, v in data['user_viewed'].items()})
            self.product_similar = defaultdict(set, {int(k): set(v) for k, v in data['product_similar'].items()})
            self.bought_together = defaultdict(
                lambda: defaultdict(int),
                {int(k): defaultdict(int, {int(k2): v2 for k2, v2 in v.items()}) 
                 for k, v in data['bought_together'].items()}
            )
            
            print(f"Knowledge graph loaded from {path}")
            return True
        except Exception as e:
            print(f"Could not load knowledge graph: {e}")
            return False
