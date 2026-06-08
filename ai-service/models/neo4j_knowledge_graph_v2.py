"""
Neo4j Knowledge Graph - Chapter 3 Specification
Nodes: User, Product
Edges: [:BUY], [:VIEW], [:SIMILAR]
"""

from typing import List, Dict, Optional
from neo4j import GraphDatabase
from datetime import datetime
import os


class Neo4jKnowledgeGraph:
    """
    Knowledge Graph theo chapter3.md:
    - Nodes: User, Product
    - Edges: BUY, VIEW, SIMILAR
    """
    
    def __init__(
        self,
        uri: str = None,
        user: str = None,
        password: str = None,
        enabled: bool = True
    ):
        """Initialize Neo4j connection"""
        self.enabled = enabled
        if not enabled:
            self.driver = None
            print("⚠ Neo4j disabled")
            return
            
        self.uri = uri or os.getenv("NEO4J_URI", "bolt://neo4j:7687")
        self.user = user or os.getenv("NEO4J_USER", "neo4j")
        self.password = password or os.getenv("NEO4J_PASSWORD", "password")
        
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=(self.user, self.password),
                max_connection_lifetime=3600
            )
            # Test connection
            self.driver.verify_connectivity()
            print(f"✓ Connected to Neo4j at {self.uri}")
            
            # Create indexes
            self._create_indexes()
            
        except Exception as e:
            print(f"✗ Failed to connect to Neo4j: {e}")
            print("⚠ Falling back to disabled mode")
            self.driver = None
            self.enabled = False
    
    def _create_indexes(self):
        """Create indexes for performance"""
        if not self.enabled or not self.driver:
            return
        
        try:
            with self.driver.session() as session:
                # Index on User ID
                session.run(
                    "CREATE INDEX user_id_index IF NOT EXISTS FOR (u:User) ON (u.id)"
                )
                
                # Index on Product ID
                session.run(
                    "CREATE INDEX product_id_index IF NOT EXISTS FOR (p:Product) ON (p.id)"
                )
                
                print("✓ Neo4j indexes created")
        except Exception as e:
            print(f"Warning: Could not create indexes: {e}")
    
    def close(self):
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
    
    def clear_all(self):
        """Clear all data from graph"""
        if not self.enabled or not self.driver:
            return
        
        try:
            with self.driver.session() as session:
                session.run("MATCH (n) DETACH DELETE n")
                print("✓ Neo4j graph cleared")
        except Exception as e:
            print(f"Error clearing graph: {e}")
    
    def add_user(self, user_id: int, name: str = None, email: str = None):
        """
        Add User node
        
        Args:
            user_id: User ID
            name: User name
            email: User email
        """
        if not self.enabled or not self.driver:
            return False
            
        try:
            with self.driver.session() as session:
                query = """
                MERGE (u:User {id: $user_id})
                SET u.name = $name, u.email = $email
                RETURN u
                """
                session.run(query, user_id=user_id, name=name, email=email)
            return True
        except Exception as e:
            print(f"Error adding user: {e}")
            return False
    
    def add_product(self, product_id: int, name: str = None, category: str = None, price: float = None):
        """
        Add Product node
        
        Args:
            product_id: Product ID
            name: Product name
            category: Product category
            price: Product price
        """
        if not self.enabled or not self.driver:
            return False
            
        try:
            with self.driver.session() as session:
                query = """
                MERGE (p:Product {id: $product_id})
                SET p.name = $name, p.category = $category, p.price = $price
                RETURN p
                """
                session.run(query, product_id=product_id, name=name, category=category, price=price)
            return True
        except Exception as e:
            print(f"Error adding product: {e}")
            return False
    
    def add_buy_relation(self, user_id: int, product_id: int, order_id: int = None, date: str = None):
        """
        Add [:BUY] relationship (User)-[:BUY]->(Product)
        
        Args:
            user_id: User ID
            product_id: Product ID
            order_id: Order ID
            date: Purchase date
        """
        if not self.enabled or not self.driver:
            return False
            
        try:
            with self.driver.session() as session:
                query = """
                MATCH (u:User {id: $user_id})
                MATCH (p:Product {id: $product_id})
                MERGE (u)-[r:BUY]->(p)
                SET r.order_id = $order_id, r.date = $date
                RETURN r
                """
                session.run(
                    query,
                    user_id=user_id,
                    product_id=product_id,
                    order_id=order_id,
                    date=date or datetime.now().isoformat()
                )
            return True
        except Exception as e:
            print(f"Error adding BUY relation: {e}")
            return False
    
    def add_view_relation(self, user_id: int, product_id: int, date: str = None):
        """
        Add [:VIEW] relationship (User)-[:VIEW]->(Product)
        
        Args:
            user_id: User ID
            product_id: Product ID
            date: View date
        """
        if not self.enabled or not self.driver:
            return False
            
        try:
            with self.driver.session() as session:
                query = """
                MATCH (u:User {id: $user_id})
                MATCH (p:Product {id: $product_id})
                MERGE (u)-[r:VIEW]->(p)
                SET r.date = $date
                RETURN r
                """
                session.run(
                    query,
                    user_id=user_id,
                    product_id=product_id,
                    date=date or datetime.now().isoformat()
                )
            return True
        except Exception as e:
            print(f"Error adding VIEW relation: {e}")
            return False
    
    def add_similar_relation(self, product_id1: int, product_id2: int, similarity: float = 0.5):
        """
        Add [:SIMILAR] relationship (Product)-[:SIMILAR]-(Product)
        
        Args:
            product_id1: First product ID
            product_id2: Second product ID
            similarity: Similarity score (0-1)
        """
        if not self.enabled or not self.driver:
            return False
            
        try:
            with self.driver.session() as session:
                query = """
                MATCH (p1:Product {id: $product_id1})
                MATCH (p2:Product {id: $product_id2})
                MERGE (p1)-[r:SIMILAR]-(p2)
                SET r.similarity = $similarity
                RETURN r
                """
                session.run(
                    query,
                    product_id1=product_id1,
                    product_id2=product_id2,
                    similarity=similarity
                )
            return True
        except Exception as e:
            print(f"Error adding SIMILAR relation: {e}")
            return False
    
    def build_from_orders(self, orders: List[Dict], products: List[Dict] = None):
        """
        Build graph from real order data
        
        Args:
            orders: List of orders from Order Service
            products: List of products from Product Service (optional)
        """
        if not self.enabled or not self.driver:
            print("⚠ Neo4j not available, skipping graph build")
            return
        
        print("Building Neo4j knowledge graph from real data...")
        
        # Add products first if provided
        if products:
            for product in products[:20]:  # Limit to 20 products
                self.add_product(
                    product_id=product.get('id'),
                    name=product.get('name'),
                    category=product.get('category'),
                    price=product.get('price')
                )
        
        # Track for similarity calculation
        user_products = {}
        product_pairs = {}
        
        # Process orders (limit to recent 50 orders)
        for order in orders[:50]:
            user_id = order.get('user')
            if not user_id:
                continue
            
            # Add user
            self.add_user(user_id)
            
            # Extract product IDs
            product_ids = []
            for item in order.get('items', []):
                product_id = item.get('product_id') or item.get('product')
                if product_id:
                    product_ids.append(product_id)
                    
                    # Add product if not added yet
                    self.add_product(product_id)
                    
                    # Add BUY relationship
                    self.add_buy_relation(
                        user_id=user_id,
                        product_id=product_id,
                        order_id=order.get('id'),
                        date=order.get('created_at')
                    )
            
            # Track for similarity
            if user_id not in user_products:
                user_products[user_id] = []
            user_products[user_id].extend(product_ids)
            
            # Track product pairs (for similarity)
            for i, pid1 in enumerate(product_ids):
                for pid2 in product_ids[i+1:]:
                    pair = tuple(sorted([pid1, pid2]))
                    product_pairs[pair] = product_pairs.get(pair, 0) + 1
        
        # Calculate and add SIMILAR relationships
        product_users = {}
        for user_id, products in user_products.items():
            for pid in products:
                if pid not in product_users:
                    product_users[pid] = set()
                product_users[pid].add(user_id)
        
        # Jaccard similarity
        product_ids = list(product_users.keys())
        similar_count = 0
        for i, pid1 in enumerate(product_ids):
            for pid2 in product_ids[i+1:i+6]:  # Limit to 5 comparisons per product
                users1 = product_users[pid1]
                users2 = product_users[pid2]
                
                intersection = len(users1 & users2)
                union = len(users1 | users2)
                
                if union > 0:
                    similarity = intersection / union
                    if similarity > 0.2:  # Only if similarity > 20%
                        self.add_similar_relation(pid1, pid2, similarity)
                        similar_count += 1
        
        stats = self.get_stats()
        print(f"✓ Neo4j graph built: {stats}")
        print(f"  - Added {similar_count} SIMILAR relationships")
    
    def get_recommendations(self, user_id: int, top_k: int = 5) -> List[int]:
        """
        Get recommendations using Cypher query from chapter3.md:
        MATCH (u:User {id: 1})-[:BUY]->(p:Product)-[:SIMILAR]->(rec:Product)
        RETURN rec LIMIT 5
        """
        if not self.enabled or not self.driver:
            return []
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (u:User {id: $user_id})-[:BUY]->(p:Product)-[:SIMILAR]->(rec:Product)
                WHERE NOT (u)-[:BUY]->(rec)
                RETURN DISTINCT rec.id as product_id, COUNT(*) as score
                ORDER BY score DESC
                LIMIT $top_k
                """
                result = session.run(query, user_id=user_id, top_k=top_k)
                return [record['product_id'] for record in result]
        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return []
    
    def get_user_purchases(self, user_id: int) -> List[int]:
        """Get products user has bought"""
        if not self.enabled or not self.driver:
            return []
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (u:User {id: $user_id})-[:BUY]->(p:Product)
                RETURN p.id as product_id
                """
                result = session.run(query, user_id=user_id)
                return [record['product_id'] for record in result]
        except Exception as e:
            print(f"Error getting purchases: {e}")
            return []
    
    def get_similar_products(self, product_id: int, top_k: int = 5) -> List[int]:
        """Get similar products"""
        if not self.enabled or not self.driver:
            return []
        
        try:
            with self.driver.session() as session:
                query = """
                MATCH (p:Product {id: $product_id})-[r:SIMILAR]-(similar:Product)
                RETURN similar.id as product_id, r.similarity as similarity
                ORDER BY r.similarity DESC
                LIMIT $top_k
                """
                result = session.run(query, product_id=product_id, top_k=top_k)
                return [record['product_id'] for record in result]
        except Exception as e:
            print(f"Error getting similar products: {e}")
            return []
    
    def get_stats(self) -> Dict:
        """Get graph statistics"""
        if not self.enabled or not self.driver:
            return {
                'total_users': 0,
                'total_products': 0,
                'total_buy_relations': 0,
                'total_view_relations': 0,
                'total_similar_relations': 0
            }
        
        try:
            with self.driver.session() as session:
                # Count users
                result = session.run("MATCH (u:User) RETURN COUNT(u) as count")
                total_users = result.single()['count']
                
                # Count products
                result = session.run("MATCH (p:Product) RETURN COUNT(p) as count")
                total_products = result.single()['count']
                
                # Count BUY relations
                result = session.run("MATCH ()-[r:BUY]->() RETURN COUNT(r) as count")
                total_buy = result.single()['count']
                
                # Count VIEW relations
                result = session.run("MATCH ()-[r:VIEW]->() RETURN COUNT(r) as count")
                total_view = result.single()['count']
                
                # Count SIMILAR relations
                result = session.run("MATCH ()-[r:SIMILAR]-() RETURN COUNT(r) as count")
                total_similar = result.single()['count'] // 2  # Undirected
                
                return {
                    'total_users': total_users,
                    'total_products': total_products,
                    'total_buy_relations': total_buy,
                    'total_view_relations': total_view,
                    'total_similar_relations': total_similar
                }
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {
                'total_users': 0,
                'total_products': 0,
                'total_buy_relations': 0,
                'total_view_relations': 0,
                'total_similar_relations': 0
            }
    
    def execute_cypher(self, query: str, parameters: Dict = None) -> List[Dict]:
        """Execute custom Cypher query"""
        if not self.enabled or not self.driver:
            return []
        
        try:
            with self.driver.session() as session:
                result = session.run(query, parameters or {})
                return [dict(record) for record in result]
        except Exception as e:
            print(f"Error executing query: {e}")
            return []
