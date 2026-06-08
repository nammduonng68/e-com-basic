from typing import List, Dict
from models import VectorStore
from .product_service import ProductServiceClient
from .llm_service import LLMService, FeedbackLearningService

class ChatbotService:
    """
    RAG-based chatbot for product consultation with LLM integration
    Uses retrieval-augmented generation pattern
    """
    
    def __init__(self, vector_store: VectorStore):
        self.vector_store = vector_store
        self.product_client = ProductServiceClient()
        self.llm_service = LLMService()
        self.feedback_service = FeedbackLearningService()
        
        # Conversation context (simple in-memory storage)
        self.conversations = {}
    
    def process_message(self, message: str, user_id: int = None, session_id: str = None) -> Dict:
        """
        Process user message and generate response
        
        Args:
            message: User's message
            user_id: User ID (optional)
            session_id: Session ID for conversation context
            
        Returns:
            Dict with 'reply' and 'products'
        """
        # 1. Retrieve relevant products using semantic search
        relevant_products = self.vector_store.search(message, top_k=5)
        
        # 2. Detect intent
        intent = self._detect_intent(message)
        
        # 3. Filter products by category if needed
        filtered_products = self._filter_by_category(message.lower(), relevant_products)
        
        # 4. Generate response using LLM or templates
        response = self._generate_response(message, filtered_products, intent)
        
        # 5. Store conversation context
        if session_id:
            if session_id not in self.conversations:
                self.conversations[session_id] = []
            self.conversations[session_id].append({
                'user': message,
                'assistant': response['reply'],
                'products': [p['id'] for p in response['products']]
            })
        
        return response
    
    def _detect_intent(self, query: str) -> Dict:
        """Detect user intent from query"""
        query_lower = query.lower()
        
        intent = {
            'type': 'general',
            'category': None,
            'price_range': None
        }
        
        # Price intent
        if any(word in query_lower for word in ['giá rẻ', 'rẻ nhất', 'tiết kiệm', 'giá tốt', 'gia re', 're nhat']):
            intent['type'] = 'price_low'
        elif any(word in query_lower for word in ['cao cấp', 'chất lượng', 'tốt nhất', 'premium', 'cao cap', 'dat nhat', 'tot nhat']):
            intent['type'] = 'price_high'
        
        # Category intent
        intent['category'] = self._detect_product_type(query_lower)
        
        return intent
    
    def _generate_response(self, query: str, products: List[Dict], intent: Dict) -> Dict:
        """
        Generate natural language response using LLM or templates
        
        Args:
            query: User query
            products: Retrieved products
            intent: Detected intent
            
        Returns:
            Dict with 'reply' and 'products'
        """
        if not products:
            return {
                'reply': "Xin lỗi, tôi không tìm thấy sản phẩm phù hợp với yêu cầu của bạn. Bạn có thể mô tả chi tiết hơn không?",
                'products': []
            }
        
        # Filter products by category/type keywords
        filtered_products = self._filter_by_category(query.lower(), products)
        
        # If filtering found no products, inform user
        if len(filtered_products) == 0:
            return {
                'reply': f"Xin lỗi, hiện tại chúng tôi không có sản phẩm nào phù hợp với '{query}'. Bạn có thể thử tìm kiếm sản phẩm khác hoặc xem các danh mục có sẵn:\n\n• Laptop\n• Điện thoại\n• Tai nghe\n• Máy tính bảng\n\nHoặc hỏi tôi về các sản phẩm khác!",
                'products': []
            }
        
        # Sort products based on intent
        if intent.get('type') == 'price_low':
            filtered_products = sorted(filtered_products, key=lambda x: float(x.get('price', 999999999)))
        elif intent.get('type') == 'price_high':
            filtered_products = sorted(filtered_products, key=lambda x: float(x.get('price', 0)), reverse=True)
        
        # Take top 3 products
        top_products = filtered_products[:min(3, len(filtered_products))]
        
        # Generate response using LLM or templates
        reply = self.llm_service.generate_product_recommendation_response(
            query=query,
            products=top_products,
            intent=intent
        )
        
        return {
            'reply': reply,
            'products': top_products
        }
    
    def _filter_by_category(self, query: str, products: List[Dict]) -> List[Dict]:
        """
        Filter products by category keywords in query - STRICT filtering with Vietnamese support
        """
        # Category keywords mapping (more comprehensive with Vietnamese variants)
        category_keywords = {
            'laptop': ['laptop', 'máy tính', 'may tinh', 'macbook', 'notebook', 'dell', 'hp', 'asus', 'lenovo', 'acer', 'xps', 'thinkpad'],
            'phone': ['điện thoại', 'dien thoai', 'phone', 'smartphone', 'iphone', 'samsung', 'galaxy', 'oppo', 'xiaomi', 'vivo', 'realme', 'mobile'],
            'tablet': ['máy tính bảng', 'may tinh bang', 'tablet', 'ipad'],
            'headphone': ['tai nghe', 'headphone', 'earphone', 'airpods', 'earbud', 'headset', 'wh-', 'sony wh'],
            'watch': ['đồng hồ', 'dong ho', 'watch', 'smartwatch', 'apple watch'],
            'camera': ['máy ảnh', 'may anh', 'camera', 'canon', 'nikon', 'sony alpha'],
            'tv': ['tivi', 'tv', 'television', 'smart tv'],
            'speaker': ['loa', 'speaker', 'bluetooth speaker'],
        }
        
        # Find matching category
        matching_categories = []
        for category, keywords in category_keywords.items():
            if any(keyword in query for keyword in keywords):
                matching_categories.append(category)
        
        if not matching_categories:
            return products
        
        # STRICT filtering - only return products that match category
        filtered = []
        seen_ids = set()
        
        for product in products:
            if product.get('id') in seen_ids:
                continue
                
            product_name_lower = product.get('name', '').lower()
            product_desc_lower = product.get('description', '').lower()
            product_text = product_name_lower + ' ' + product_desc_lower
            
            for category in matching_categories:
                keywords = category_keywords[category]
                # Check if ANY keyword matches
                if any(keyword in product_text for keyword in keywords):
                    filtered.append(product)
                    seen_ids.add(product.get('id'))
                    break
        
        # If no match found, return empty to trigger "no products" message
        return filtered
    
    def _detect_product_type(self, query: str) -> str:
        """
        Detect product type from query for better response
        """
        if any(word in query for word in ['laptop', 'máy tính', 'may tinh', 'macbook']):
            return 'laptop'
        elif any(word in query for word in ['điện thoại', 'dien thoai', 'phone', 'smartphone']):
            return 'điện thoại'
        elif any(word in query for word in ['tablet', 'ipad', 'máy tính bảng']):
            return 'máy tính bảng'
        elif any(word in query for word in ['tai nghe', 'headphone', 'earphone']):
            return 'tai nghe'
        elif any(word in query for word in ['đồng hồ', 'watch', 'smartwatch']):
            return 'đồng hồ thông minh'
        elif any(word in query for word in ['camera', 'máy ảnh']):
            return 'máy ảnh'
        
        return None
    
    def get_conversation_history(self, session_id: str) -> List[Dict]:
        """Get conversation history for a session"""
        return self.conversations.get(session_id, [])
    
    def clear_conversation(self, session_id: str):
        """Clear conversation history"""
        if session_id in self.conversations:
            del self.conversations[session_id]
