import requests
from typing import List, Dict
from config import settings

class OrderServiceClient:
    """Client to communicate with Order Service"""
    
    def __init__(self):
        self.base_url = settings.ORDER_SERVICE_URL
    
    def get_all_orders(self) -> List[Dict]:
        """Fetch all orders (for building knowledge graph)"""
        try:
            # This would need internal service authentication in production
            response = requests.get(
                f"{self.base_url}/orders/",
                headers={'X-Internal-Service': 'ai-service'},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return data if isinstance(data, list) else data.get('results', [])
            return []
        except Exception as e:
            print(f"Error fetching orders: {e}")
            return []
    
    def get_user_orders(self, user_id: int) -> List[Dict]:
        """Fetch orders for a specific user"""
        try:
            response = requests.get(
                f"{self.base_url}/orders/",
                params={'user_id': user_id},
                headers={'X-Internal-Service': 'ai-service'},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                return data if isinstance(data, list) else data.get('results', [])
            return []
        except Exception as e:
            print(f"Error fetching user orders: {e}")
            return []
