"""
Neo4j-based Knowledge Graph for product relationships
Replaces in-memory dictionary with persistent graph database
"""

from typing import List, Dict, Optional
from neo4j import GraphDatabase
import os


class Neo4jKnowledgeGraph:
    """
    Knowledge Graph using Neo4j for persistent storage
    
    Features:
    - User-Product interactions
    - Product similarity relationships
    - Frequently bought together
    - Category relationships
    - Persistent storage
    - Cypher query support
    """
    
    def __init__(
        self,
        uri: str = None,
        user: str = None,
        password: str = None
    ):
        """
        Initialize Neo4j connection
        
        Args:
            uri: Neo4j URI (default: from env or bolt://neo4j:7687)
            user: Neo4j username (default: from env or neo4j)
            password: Neo4j password (default: from env or password)
        """
        self.uri = uri or os.getenv("NEO4J_URI", "bolt://neo4j:7687")
        self.user = user or os.getenv("NEO4J_USER", "neo4j")
        self.password = password or os.getenv("NEO4J_PASSWORD", "password")
        
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=(self.user, self.password)
            )
            # Test connection
            self.driver.verify_connectivity()
            print(f"✓ Connected to Neo4j at {self.uri}")
            
            # Create indexes for performance
            self._create_indexes()
            
        except Exception as e:
            print(f"✗ Failed to connect to Neo4j: {e}")
            print(f"  URI: {self.uri}")
            print(f"  User: {self.user}")
            print("⚠ Falling back to in-memory mode")
            self.driver = None
    
    def _create_indexes(self):
        """Create indexes for better query performance"""
        if not self.driver:
            return
        
        with self.driver.session() as session:
            # Index on User ID
            session.run(
                "CREATE INDEX user_id_index IF NOT EXISTS FOR (u:User) ON (u.user_id)"
            )
            
            # Index on Product ID
            session.run(
                "CREATE INDEX product_id_index IF NOT EXISTS FOR (p:Product) ON (p.product_id)"
            )
            
            # Index on Category
            session.run(
                "CREATE INDEX category_index IF NOT EXISTS FOR (p:Product) ON (p.category)"
            )
            
            print("✓ Neo4j indexes created")
    
    def close(self):
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
    
    def clear_all(self):
        """Clear all data from graph (use with caution!)"""
        if not self.driver:
            return
        
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            print("✓ Neo4j graph cleared")
    
    def add_user(self, user_id: int, metadata: Dict = None):
        """
        Add or update a user node
        
        Args:
            user_id: User ID
            metadata: Additional user metadata
        """
        if not self.driver:
            return
        
        with self.driver.session() as session:
            query = """
            MERGE (u:User {user_id: $user_id})
            SET u += $metadata
            RETURN u
            """
            session.run(query, user_id=user_id, metadata=metadata or {})
    
    def add_product(self, product_id: int, name: str = None, category: str = None, metadata: Dict = None):
        """
        Add or update a product node
        
        Args:
            product_id: Product ID
            name: Product name
            category: Product category
            metadata: Additional product metadata
        """
        if not self.driver:
            return
        
        with self.driver.session() as session:
            props = metadata or {}
            if name:
                props['name'] = name
            if category:
                props['category'] = category
            
            query = """
            MERGE (p:Product {product_id: $product_id})
            SET p += $props
            RETURN p
            """
            session.run(query, product_id=product_id, props=props)
    
    def add_interaction(
        self,
        user_id: int,
        product_id: int,
        interaction_type: str = 'VIEWED',
        weight: float = 1.0,
        metadata: Dict = None
    ):
        """
        Add user-product interaction
        
        Args:
            user_id: User ID
            product_id: Product ID
            interaction_type: Type (VIEWED, CLICKED, PURCHASED, RATED)
            weight: Interaction weight
            metadata: Additional metadata (e.g., rating, timestamp)
        """
        if not self.driver:
            return
        
        with self.driver.session() as session:
            props = metadata or {}
            props['weight'] = weight
            
            query = f"""
            MERGE (u:User {{user_id: $user_id}})
            MERGE (p:Product {{product_id: $product_id}})
            MERGE (u)-[r:{interaction_type}]->(p)
            SET r += $props
            RETURN r
            """
            session.run(query, user_id=user_id, product_id=product_id, props=props)
    
    def add_similar_products(self, product_id1: int, product_id2: int, similarity: float):
        """
        Add similarity relationship between products
        
        Args:
            product_id1: First product ID
            product_id2: Second product ID
            similarity: Similarity score (0-1)
        """
        if not self.driver:
            return
        
        with self.driver.session() as session:
            query = """
            MERGE (p1:Product {product_id: $product_id1})
            MERGE (p2:Product {product_id: $product_id2})
            MERGE (p1)-[r:SIMILAR_TO]-(p2)
            SET r.similarity = $similarity
            RETURN r
            """
            session.run(
                query,
                product_id1=product_id1,
                product_id2=product_id2,
                similarity=similarity
            )
    
    def add_bought_together(self, product_id1: int, product_id2: int, count: int = 1):
        """
        Add or increment bought-together relationship
        
        Args:
            product_id1: First product ID
            product_id2: Second product ID
            count: Number of times bought together
        """
        if not self.driver:
            return
        
        with self.driver.session() as session:
            query = """
            MERGE (p1:Product {product_id: $product_id1})
            MERGE (p2:Product {product_id: $product_id2})
            MERGE (p1)-[r:BOUGHT_TOGETHER]-(p2)
            ON CREATE SET r.count = $count
            ON MATCH SET r.count = r.count + $count
            RETURN r
            """
            session.run(
                query,
                product_id1=product_id1,
                product_id2=product_id2,
                count=count
            )
    
    def build_from_orders(self, orders: List[Dict]):
        """
        Build knowledge graph from order history
        
        Args:
            orders: List of order dictionaries
        """
        if not self.driver:
            print("⚠ Neo4j not available, skipping graph build")
            return
        
        print("Building Neo4j knowledge graph from orders...")
        
        user_products = {}
        product_pairs = {}
        
        for order in orders:
            user_id = order.get('user')
            if not user_id:
                continue
            
            # Add user
            self.add_user(user_id)
            
            # Extract product IDs from order items
            product_ids = []
            for item in order.get('items', []):
                product_id = item.get('product_id') or item.get('product')
                if product_id:
                    product_ids.append(product_id)
                    
                    # Add product
                    self.add_product(product_id)
                    
                    # Add purchase interaction
                    self.add_interaction(
                        user_id=user_id,
                        product_id=product_id,
                        interaction_type='PURCHASED',
                        weight=2.0,
                        metadata={'order_id': order.get('id')}
                    )
            
            # Track user's products for similarity
            if user_id not in user_products:
                user_products[user_id] = []
            user_products[user_id].extend(product_ids)
            
            # Track product pairs for bought-together
            for i, pid1 in enumerate(product_ids):
                for pid2 in product_ids[i+1:]:
                    pair = tuple(sorted([pid1, pid2]))
                    product_pairs[pair] = product_pairs.get(pair, 0) + 1
        
        # Add bought-together relationships
        for (pid1, pid2), count in product_pairs.items():
            self.add_bought_together(pid1, pid2, count)
        
        # Add similarity relationships (products bought by same users)
        product_users = {}
        for user_id, products in user_products.items():
            for pid in products:
                if pid not in product_users:
                    product_users[pid] = set()
                product_users[pid].add(user_id)
        
        # Calculate Jaccard similarity
        product_ids = list(product_users.keys())
        for i, pid1 in enumerate(product_ids):
            for pid2 in product_ids[i+1:]:
                users1 = product_users[pid1]
                users2 = product_users[pid2]
                
                intersection = len(users1 & users2)
                union = len(users1 | users2)
                
                if union > 0:
                    similarity = intersection / union
                    if similarity > 0.1:  # Only add if similarity > 10%
                        self.add_similar_products(pid1, pid2, similarity)
        
        stats = self.get_stats()
        print(f"✓ Neo4j graph built: {stats}")
    
    def get_recommendations_for_user(self, user_id: int, top_k: int = 5) -> List[int]:
        """
        Get product recommendations for a user
        
        Uses collaborative filtering based on:
        - Products purchased by similar users
        - Products similar to user's purchases
        
        Args:
            user_id: User ID
            top_k: Number of recommendations
            
        Returns:
            List of product IDs
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            # Find products purchased by similar users
            query = """
            MATCH (u:User {user_id: $user_id})-[:PURCHASED]->(p1:Product)
            MATCH (other:User)-[:PURCHASED]->(p1)
            MATCH (other)-[:PURCHASED]->(p2:Product)
            WHERE NOT (u)-[:PURCHASED]->(p2)
            WITH p2, COUNT(DISTINCT other) as score
            RETURN p2.product_id as product_id, score
            ORDER BY score DESC
            LIMIT $top_k
            """
            result = session.run(query, user_id=user_id, top_k=top_k)
            return [record['product_id'] for record in result]
    
    def get_similar_products(self, product_id: int, top_k: int = 5) -> List[int]:
        """
        Get similar products
        
        Args:
            product_id: Product ID
            top_k: Number of similar products
            
        Returns:
            List of product IDs
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            query = """
            MATCH (p1:Product {product_id: $product_id})-[r:SIMILAR_TO]-(p2:Product)
            RETURN p2.product_id as product_id, r.similarity as similarity
            ORDER BY r.similarity DESC
            LIMIT $top_k
            """
            result = session.run(query, product_id=product_id, top_k=top_k)
            return [record['product_id'] for record in result]
    
    def get_frequently_bought_together(self, product_id: int, top_k: int = 5) -> List[Dict]:
        """
        Get products frequently bought together
        
        Args:
            product_id: Product ID
            top_k: Number of products
            
        Returns:
            List of dicts with product_id and count
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            query = """
            MATCH (p1:Product {product_id: $product_id})-[r:BOUGHT_TOGETHER]-(p2:Product)
            RETURN p2.product_id as product_id, r.count as count
            ORDER BY r.count DESC
            LIMIT $top_k
            """
            result = session.run(query, product_id=product_id, top_k=top_k)
            return [
                {'product_id': record['product_id'], 'count': record['count']}
                for record in result
            ]
    
    def get_products_by_category(self, category: str, limit: int = 10) -> List[int]:
        """
        Get products in a category
        
        Args:
            category: Category name
            limit: Maximum number of products
            
        Returns:
            List of product IDs
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            query = """
            MATCH (p:Product {category: $category})
            RETURN p.product_id as product_id
            LIMIT $limit
            """
            result = session.run(query, category=category, limit=limit)
            return [record['product_id'] for record in result]
    
    def get_user_purchase_history(self, user_id: int) -> List[int]:
        """
        Get user's purchase history
        
        Args:
            user_id: User ID
            
        Returns:
            List of product IDs
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            query = """
            MATCH (u:User {user_id: $user_id})-[:PURCHASED]->(p:Product)
            RETURN p.product_id as product_id
            """
            result = session.run(query, user_id=user_id)
            return [record['product_id'] for record in result]
    
    def get_stats(self) -> Dict:
        """
        Get knowledge graph statistics
        
        Returns:
            Dict with graph statistics
        """
        if not self.driver:
            return {
                'total_users': 0,
                'total_products': 0,
                'total_interactions': 0,
                'total_similar_relationships': 0,
                'total_bought_together': 0
            }
        
        with self.driver.session() as session:
            # Count users
            result = session.run("MATCH (u:User) RETURN COUNT(u) as count")
            total_users = result.single()['count']
            
            # Count products
            result = session.run("MATCH (p:Product) RETURN COUNT(p) as count")
            total_products = result.single()['count']
            
            # Count interactions
            result = session.run("MATCH ()-[r:PURCHASED]->() RETURN COUNT(r) as count")
            total_interactions = result.single()['count']
            
            # Count similar relationships
            result = session.run("MATCH ()-[r:SIMILAR_TO]-() RETURN COUNT(r) as count")
            total_similar = result.single()['count'] // 2  # Undirected, so divide by 2
            
            # Count bought-together relationships
            result = session.run("MATCH ()-[r:BOUGHT_TOGETHER]-() RETURN COUNT(r) as count")
            total_bought_together = result.single()['count'] // 2
            
            return {
                'total_users': total_users,
                'total_products': total_products,
                'total_interactions': total_interactions,
                'total_similar_relationships': total_similar,
                'total_bought_together': total_bought_together
            }
    
    def execute_cypher(self, query: str, parameters: Dict = None) -> List[Dict]:
        """
        Execute custom Cypher query
        
        Args:
            query: Cypher query string
            parameters: Query parameters
            
        Returns:
            List of result records as dicts
        """
        if not self.driver:
            return []
        
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [dict(record) for record in result]
