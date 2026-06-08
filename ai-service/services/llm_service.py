"""
LLM Service for intelligent response generation
Supports OpenAI GPT, Anthropic Claude, and fallback to templates
"""

from typing import List, Dict, Optional
import json
from datetime import datetime
from config import settings

class LLMService:
    """Service for generating intelligent responses using LLMs"""
    
    def __init__(self):
        self.use_llm = settings.USE_LLM
        self.provider = settings.LLM_PROVIDER
        
        # Initialize LLM client based on provider
        if self.use_llm:
            if self.provider == "openai" and settings.OPENAI_API_KEY:
                try:
                    import openai
                    self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
                    self.model = settings.OPENAI_MODEL
                    print(f"✓ LLM initialized: OpenAI {self.model}")
                except Exception as e:
                    print(f"✗ Failed to initialize OpenAI: {e}")
                    self.use_llm = False
                    
            elif self.provider == "anthropic" and settings.ANTHROPIC_API_KEY:
                try:
                    import anthropic
                    self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
                    self.model = settings.ANTHROPIC_MODEL
                    print(f"✓ LLM initialized: Anthropic {self.model}")
                except Exception as e:
                    print(f"✗ Failed to initialize Anthropic: {e}")
                    self.use_llm = False
            else:
                print("⚠ LLM enabled but no API key provided, falling back to templates")
                self.use_llm = False
        else:
            print("ℹ LLM disabled, using template-based responses")
    
    def generate_product_recommendation_response(
        self, 
        query: str, 
        products: List[Dict],
        intent: Dict = None
    ) -> str:
        """
        Generate intelligent response for product recommendations
        
        Args:
            query: User's query
            products: List of recommended products
            intent: Detected intent (price, quality, category, etc.)
            
        Returns:
            Natural language response
        """
        if not self.use_llm:
            return self._generate_template_response(query, products, intent)
        
        try:
            # Prepare context from products
            products_context = self._format_products_for_llm(products)
            
            # Build prompt
            system_prompt = """Bạn là trợ lý mua sắm AI thông minh và thân thiện.
Nhiệm vụ của bạn là tư vấn sản phẩm cho khách hàng dựa trên:
- Câu hỏi của khách hàng
- Danh sách sản phẩm phù hợp đã được tìm kiếm

Hãy:
1. Trả lời bằng tiếng Việt tự nhiên, thân thiện
2. Giới thiệu 2-3 sản phẩm phù hợp nhất
3. Nêu rõ tên, giá và điểm nổi bật của từng sản phẩm
4. Đưa ra lời khuyên hữu ích
5. Khuyến khích khách hàng hỏi thêm

Không được:
- Bịa đặt thông tin không có trong danh sách
- Giới thiệu quá 3 sản phẩm
- Sử dụng ngôn ngữ quá kỹ thuật"""

            user_prompt = f"""Câu hỏi của khách hàng: "{query}"

Danh sách sản phẩm phù hợp:
{products_context}

Hãy tư vấn cho khách hàng."""

            # Call LLM based on provider
            if self.provider == "openai":
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=settings.LLM_TEMPERATURE,
                    max_tokens=settings.LLM_MAX_TOKENS
                )
                return response.choices[0].message.content
                
            elif self.provider == "anthropic":
                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=settings.LLM_MAX_TOKENS,
                    temperature=settings.LLM_TEMPERATURE,
                    system=system_prompt,
                    messages=[
                        {"role": "user", "content": user_prompt}
                    ]
                )
                return response.content[0].text
                
        except Exception as e:
            print(f"✗ LLM generation failed: {e}, falling back to template")
            return self._generate_template_response(query, products, intent)
    
    def _format_products_for_llm(self, products: List[Dict]) -> str:
        """Format products for LLM context"""
        formatted = []
        for i, product in enumerate(products[:3], 1):
            price = float(product.get('price', 0))
            formatted.append(
                f"{i}. {product['name']}\n"
                f"   Giá: {price:,.0f}đ\n"
                f"   Mô tả: {product.get('description', 'N/A')[:100]}"
            )
        return "\n\n".join(formatted)
    
    def _generate_template_response(
        self, 
        query: str, 
        products: List[Dict],
        intent: Dict = None
    ) -> str:
        """Fallback template-based response"""
        if not products:
            return "Xin lỗi, tôi không tìm thấy sản phẩm phù hợp. Bạn có thể mô tả chi tiết hơn không?"
        
        # Detect intent
        query_lower = query.lower()
        
        # Build response based on intent
        if intent and intent.get('type') == 'price_low':
            intro = f"Dựa trên yêu cầu tìm sản phẩm giá tốt, tôi gợi ý {len(products)} sản phẩm:"
        elif intent and intent.get('type') == 'price_high':
            intro = f"Tôi gợi ý {len(products)} sản phẩm cao cấp phù hợp:"
        elif intent and intent.get('category'):
            intro = f"Tôi tìm thấy {len(products)} {intent['category']} phù hợp:"
        else:
            intro = f"Dựa trên tìm kiếm của bạn, tôi tìm thấy {len(products)} sản phẩm:"
        
        # List products
        product_list = []
        for i, product in enumerate(products, 1):
            price = float(product.get('price', 0))
            desc = product.get('description', '')[:80]
            product_list.append(
                f"{i}. **{product['name']}** - {price:,.0f}đ\n"
                f"   {desc}..."
            )
        
        # Add helpful tip
        tips = [
            "\n💡 Bạn có thể hỏi thêm về thông số kỹ thuật hoặc so sánh các sản phẩm!",
            "\n💬 Bạn muốn biết thêm chi tiết về sản phẩm nào?",
            "\n✨ Hãy cho tôi biết nếu bạn cần tư vấn thêm!"
        ]
        
        import random
        tip = random.choice(tips)
        
        return intro + "\n\n" + "\n".join(product_list) + tip


class FeedbackLearningService:
    """Service for collecting and learning from user feedback"""
    
    def __init__(self):
        self.feedback_db_path = settings.FEEDBACK_DB_PATH
        self.enable_learning = settings.ENABLE_FEEDBACK_LEARNING
        self.feedback_data = self._load_feedback()
        
    def _load_feedback(self) -> List[Dict]:
        """Load feedback from storage"""
        try:
            import os
            if os.path.exists(self.feedback_db_path):
                with open(self.feedback_db_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Could not load feedback: {e}")
        return []
    
    def _save_feedback(self):
        """Save feedback to storage"""
        try:
            import os
            os.makedirs(os.path.dirname(self.feedback_db_path), exist_ok=True)
            with open(self.feedback_db_path, 'w', encoding='utf-8') as f:
                json.dump(self.feedback_data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Could not save feedback: {e}")
    
    def record_feedback(
        self, 
        query: str, 
        products: List[Dict],
        user_action: str,  # clicked, purchased, ignored
        product_id: int = None,
        rating: int = None
    ):
        """
        Record user feedback for learning
        
        Args:
            query: User's query
            products: Products that were recommended
            user_action: What user did (clicked, purchased, ignored)
            product_id: Which product user interacted with
            rating: User rating (1-5)
        """
        if not self.enable_learning:
            return
        
        feedback = {
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'recommended_products': [p['id'] for p in products],
            'user_action': user_action,
            'product_id': product_id,
            'rating': rating
        }
        
        self.feedback_data.append(feedback)
        self._save_feedback()
        
        # Check if we should trigger retraining
        if len(self.feedback_data) >= settings.AUTO_RETRAIN_THRESHOLD:
            print(f"⚠ Feedback threshold reached ({len(self.feedback_data)}), consider retraining")
    
    def get_feedback_stats(self) -> Dict:
        """Get statistics about collected feedback"""
        if not self.feedback_data:
            return {
                'total_feedbacks': 0,
                'actions': {},
                'avg_rating': 0
            }
        
        actions = {}
        ratings = []
        
        for feedback in self.feedback_data:
            action = feedback.get('user_action', 'unknown')
            actions[action] = actions.get(action, 0) + 1
            
            if feedback.get('rating'):
                ratings.append(feedback['rating'])
        
        return {
            'total_feedbacks': len(self.feedback_data),
            'actions': actions,
            'avg_rating': sum(ratings) / len(ratings) if ratings else 0,
            'ready_for_retrain': len(self.feedback_data) >= settings.AUTO_RETRAIN_THRESHOLD
        }
