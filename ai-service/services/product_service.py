import requests
from typing import List, Dict, Optional
from config import settings

class ProductServiceClient:
    """Client to communicate with Product Service"""
    
    def __init__(self):
        self.base_url = settings.PRODUCT_SERVICE_URL
    
    def get_all_products(self) -> List[Dict]:
        """Fetch all products from product service"""
        try:
            response = requests.get(f"{self.base_url}/products/", timeout=5)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error fetching products: {e}")
            return []
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        """Fetch a single product by ID"""
        try:
            response = requests.get(f"{self.base_url}/products/{product_id}/", timeout=2)
            if response.status_code == 200:
                return response.json()
            return None
        except Exception as e:
            print(f"Error fetching product {product_id}: {e}")
            return None
    
    def get_products_by_ids(self, product_ids: List[int]) -> List[Dict]:
        """Fetch multiple products by IDs"""
        products = []
        for product_id in product_ids:
            product = self.get_product(product_id)
            if product:
                products.append(product)
        return products
    
    def search_products(self, query: str, category: str = None) -> List[Dict]:
        """Search products"""
        try:
            params = {'search': query}
            if category:
                params['category'] = category
            
            response = requests.get(f"{self.base_url}/products/", params=params, timeout=5)
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error searching products: {e}")
            return []
