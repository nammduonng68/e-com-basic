# AI Service - E-Commerce Recommendation & Chatbot

AI-powered product recommendation and consultation service for the e-commerce platform.

## Features

### 1. **Hybrid Recommendation System**
Combines multiple AI techniques for accurate product recommendations:
- **LSTM Model**: Sequence-based recommendations from user behavior
- **Knowledge Graph**: Relationship-based recommendations (similar products, bought together)
- **Vector Store (FAISS)**: Content-based recommendations using semantic similarity

### 2. **RAG-based Chatbot**
Intelligent chatbot for product consultation:
- Natural language understanding
- Semantic product search
- Context-aware responses
- Conversation history tracking

### 3. **Multiple Recommendation Contexts**
- Personalized recommendations for users
- Similar product recommendations
- Trending products
- Cart-based recommendations (cross-sell/up-sell)

## Architecture

```
ai-service/
├── main.py                 # FastAPI application
├── config.py               # Configuration settings
├── models/
│   ├── lstm_model.py       # LSTM recommendation model
│   ├── vector_store.py     # FAISS vector store for semantic search
│   └── knowledge_graph.py  # In-memory knowledge graph
├── services/
│   ├── recommendation_service.py  # Hybrid recommendation logic
│   ├── chatbot_service.py         # RAG-based chatbot
│   ├── product_service.py         # Product service client
│   └── order_service.py           # Order service client
├── Dockerfile
└── requirements.txt
```

## API Endpoints

### Health Check
```http
GET /health
```

### Recommendations

#### Get Hybrid Recommendations
```http
POST /recommend
Content-Type: application/json

{
  "user_id": 1,
  "product_id": 2,
  "context": "cart",
  "top_k": 5
}
```

#### Get User Recommendations
```http
GET /recommend/user/{user_id}?top_k=5
```

#### Get Similar Products
```http
GET /recommend/product/{product_id}?top_k=5
```

#### Get Trending Products
```http
GET /recommend/trending?top_k=10
```

### Chatbot

#### Send Message
```http
POST /chatbot/message
Content-Type: application/json

{
  "message": "Tôi cần laptop giá rẻ cho văn phòng",
  "user_id": 1,
  "session_id": "session-123"
}
```

Response:
```json
{
  "reply": "Dựa trên tìm kiếm của bạn, tôi tìm thấy 3 sản phẩm phù hợp:\n\n1. **Dell XPS 15** - 25.000.000đ\n...",
  "products": [
    {
      "id": 1,
      "name": "Dell XPS 15",
      "price": "25000000.00",
      ...
    }
  ],
  "session_id": "session-123"
}
```

#### Get Conversation History
```http
GET /chatbot/history/{session_id}
```

#### Clear Conversation
```http
DELETE /chatbot/history/{session_id}
```

### Admin

#### Reinitialize System
```http
POST /admin/reinitialize
```

#### Get System Stats
```http
GET /admin/stats
```

## Technology Stack

- **Framework**: FastAPI (async Python web framework)
- **ML/AI**:
  - PyTorch (LSTM model)
  - Sentence Transformers (text embeddings)
  - FAISS (vector similarity search)
- **Communication**: REST API calls to other microservices

## Setup & Installation

### Local Development

1. Install dependencies:
```bash
cd ai-service
pip install -r requirements.txt
```

2. Run the service:
```bash
uvicorn main:app --host 0.0.0.0 --port 8006 --reload
```

3. Access API documentation:
```
http://localhost:8006/docs
```

### Docker

Build and run with Docker Compose:
```bash
cd infrastructure
docker-compose up -d ai-service
```

## How It Works

### 1. Initialization
On startup, the AI service:
1. Fetches all products from Product Service
2. Generates embeddings and builds vector store
3. Fetches order history from Order Service
4. Builds knowledge graph from order data

### 2. Recommendation Flow

```
User Request
    ↓
Hybrid Recommendation Engine
    ├─→ LSTM Model (30% weight)
    │   └─→ Predicts next products from sequence
    ├─→ Knowledge Graph (40% weight)
    │   ├─→ Similar products
    │   └─→ Frequently bought together
    └─→ Vector Store (30% weight)
        └─→ Content-based similarity
    ↓
Weighted Score Aggregation
    ↓
Top-K Products
    ↓
Fetch Full Product Details
    ↓
Return Recommendations
```

### 3. Chatbot Flow (RAG)

```
User Message
    ↓
Semantic Search (Vector Store)
    ↓
Retrieve Top-K Relevant Products
    ↓
Generate Response
    ├─→ Detect Intent (price, quality, etc.)
    ├─→ Sort/Filter Products
    └─→ Format Natural Language Response
    ↓
Return Reply + Products
```

## Configuration

Environment variables (`.env`):
```env
PRODUCT_SERVICE_URL=http://product-service:8001
USER_SERVICE_URL=http://user-service:8000
ORDER_SERVICE_URL=http://order-service:8003
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
TOP_K_RECOMMENDATIONS=5
```

## Model Training (Future)

The LSTM model can be trained with historical user behavior data:

```python
from models import LSTMModelManager

# Prepare training data
training_data = load_user_sequences()

# Train model
model_manager = LSTMModelManager()
model_manager.train_model(training_data, epochs=10)
```

## Performance Considerations

### Vector Store
- Uses FAISS for efficient similarity search
- Embeddings are generated once on startup
- Can be persisted to disk for faster restarts

### Knowledge Graph
- In-memory graph for fast lookups
- Can be replaced with Neo4j for production scale
- Supports millions of relationships

### LSTM Model
- Lightweight model (~1MB)
- Fast inference (<10ms per prediction)
- Can be retrained periodically with new data

## Integration with Frontend

### Example: Product Page Recommendations
```javascript
// Fetch similar products
const response = await fetch(
  'http://localhost:8080/ai/recommend/product/2?top_k=5'
);
const data = await response.json();
console.log(data.similar_products);
```

### Example: Chatbot Integration
```javascript
// Send message to chatbot
const response = await fetch('http://localhost:8080/ai/chatbot/message', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: 'Tôi cần laptop gaming',
    session_id: 'user-session-123'
  })
});
const data = await response.json();
console.log(data.reply);
console.log(data.products);
```

## Future Enhancements

1. **LLM Integration**: Replace template-based responses with GPT-4/Claude
2. **Real-time Learning**: Update models based on user interactions
3. **A/B Testing**: Test different recommendation strategies
4. **Personalization**: Deep user profiling and preferences
5. **Multi-modal**: Image-based product search
6. **Collaborative Filtering**: User-user similarity recommendations

## Monitoring

Key metrics to monitor:
- Recommendation accuracy (click-through rate)
- Response time
- Model inference time
- Vector store size
- Knowledge graph statistics

## License

Part of the ecom-final microservices platform.
