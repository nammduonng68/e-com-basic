"""
Load real data from Order Service and Product Service into Neo4j
"""

import requests
import sys

# Service URLs (internal Docker network)
ORDER_SERVICE_URL = "http://order-service:8003"
PRODUCT_SERVICE_URL = "http://product-service:8001"
AI_SERVICE_URL = "http://localhost:8006"

def fetch_orders():
    """Fetch orders from Order Service"""
    try:
        # Try GraphQL endpoint first
        response = requests.post(
            f"{ORDER_SERVICE_URL}/graphql/",
            json={"query": "{ orders { id user items { productId product quantity } createdAt } }"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            orders = data.get('data', {}).get('orders', [])
            print(f"✓ Fetched {len(orders)} orders via GraphQL")
            return orders
        
        # Fallback to REST API
        response = requests.get(f"{ORDER_SERVICE_URL}/api/orders/", timeout=10)
        if response.status_code == 200:
            orders = response.json()
            print(f"✓ Fetched {len(orders)} orders via REST")
            return orders
        else:
            print(f"✗ Failed to fetch orders: {response.status_code}")
            return []
    except Exception as e:
        print(f"✗ Error fetching orders: {e}")
        return []

def fetch_products():
    """Fetch products from Product Service"""
    try:
        # Try GraphQL endpoint first
        response = requests.post(
            f"{PRODUCT_SERVICE_URL}/graphql/",
            json={"query": "{ products { id name category price } }"},
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            products = data.get('data', {}).get('products', [])
            print(f"✓ Fetched {len(products)} products via GraphQL")
            return products
        
        # Fallback to REST API
        response = requests.get(f"{PRODUCT_SERVICE_URL}/api/products/", timeout=10)
        if response.status_code == 200:
            products = response.json()
            print(f"✓ Fetched {len(products)} products via REST")
            return products
        else:
            print(f"✗ Failed to fetch products: {response.status_code}")
            return []
    except Exception as e:
        print(f"✗ Error fetching products: {e}")
        return []

def rebuild_neo4j_graph():
    """Rebuild Neo4j graph with real data"""
    try:
        print("\n=== Loading Real Data into Neo4j ===\n")
        
        # Fetch data
        orders = fetch_orders()
        products = fetch_products()
        
        if not orders:
            print("⚠ No orders found, cannot build graph")
            return False
        
        # Call AI Service to rebuild graph
        print(f"\nBuilding graph with {len(orders)} orders and {len(products)} products...")
        response = requests.post(
            f"{AI_SERVICE_URL}/neo4j/rebuild",
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✓ Graph rebuilt successfully!")
            print(f"  Stats: {result.get('stats', {})}")
            return True
        else:
            print(f"✗ Failed to rebuild graph: {response.status_code}")
            print(f"  Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error rebuilding graph: {e}")
        return False

def check_neo4j_status():
    """Check Neo4j connection status"""
    try:
        response = requests.get(f"{AI_SERVICE_URL}/neo4j/status", timeout=10)
        if response.status_code == 200:
            status = response.json()
            print(f"\n=== Neo4j Status ===")
            print(f"  Connected: {status.get('connected')}")
            print(f"  URI: {status.get('uri')}")
            print(f"  Stats: {status.get('stats', {})}")
            return status.get('connected', False)
        else:
            print(f"✗ Failed to check status: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error checking status: {e}")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("  Neo4j Real Data Loader")
    print("=" * 60)
    
    # Check Neo4j status
    if not check_neo4j_status():
        print("\n✗ Neo4j is not connected. Please check the service.")
        sys.exit(1)
    
    # Rebuild graph
    if rebuild_neo4j_graph():
        print("\n" + "=" * 60)
        print("  ✓ SUCCESS! Neo4j graph loaded with real data")
        print("=" * 60)
        
        # Show final status
        check_neo4j_status()
        
        print("\n📍 Next Steps:")
        print("  1. Open Neo4j Browser: http://localhost:7474")
        print("  2. Login: neo4j / password")
        print("  3. Run query: MATCH (n) RETURN n LIMIT 100")
        print("\n🎨 Enjoy your graph visualization!")
    else:
        print("\n✗ Failed to load data")
        sys.exit(1)
