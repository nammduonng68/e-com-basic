from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn

from config import settings
from services import (
    RecommendationService,
    ChatbotService,
    ProductServiceClient,
    OrderServiceClient,
    LSTMTrainingService,
    FeedbackLearningService,
    ABTestingService,
    ModelRetrainingScheduler
)

# Initialize FastAPI app
app = FastAPI(
    title="AI Service - E-Commerce Recommendation & Chatbot",
    description="AI-powered product recommendation and consultation service",
    version=settings.VERSION
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
recommendation_service = RecommendationService()
chatbot_service = None  # Will be initialized after vector store is ready
training_service = LSTMTrainingService()
feedback_service = FeedbackLearningService()
order_client = OrderServiceClient()
ab_testing_service = ABTestingService()
retraining_scheduler = None  # Will be initialized in startup

# Pydantic models
class RecommendationRequest(BaseModel):
    user_id: Optional[int] = None
    product_id: Optional[int] = None
    context: str = 'general'
    top_k: int = 5

class ChatbotRequest(BaseModel):
    message: str
    user_id: Optional[int] = None
    session_id: Optional[str] = None

class ChatbotResponse(BaseModel):
    reply: str
    products: List[dict]
    session_id: Optional[str] = None

class FeedbackRequest(BaseModel):
    query: str
    product_ids: List[int]
    user_action: str  # clicked, purchased, ignored
    product_id: Optional[int] = None
    rating: Optional[int] = None

class TrainingRequest(BaseModel):
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 0.001

class ABTestRequest(BaseModel):
    name: str
    description: str
    variants: Dict[str, Dict[str, float]]
    traffic_split: Dict[str, float]
    success_metric: str = 'click_through_rate'
    min_sample_size: int = 100

class ABTestEventRequest(BaseModel):
    experiment_name: str
    variant: str
    event_type: str  # impression, click, purchase
    revenue: Optional[float] = None
    rating: Optional[int] = None

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize AI models and data on startup"""
    global chatbot_service, retraining_scheduler
    
    print("=" * 50)
    print("Starting AI Service...")
    print("=" * 50)
    
    # Initialize recommendation system
    recommendation_service.initialize()
    
    # Initialize chatbot with the same vector store
    chatbot_service = ChatbotService(recommendation_service.vector_store)
    
    # Initialize retraining scheduler
    retraining_scheduler = ModelRetrainingScheduler(training_service, order_client)
    retraining_scheduler.setup_default_schedule()
    retraining_scheduler.start()
    
    print("=" * 50)
    print("AI Service ready!")
    print("=" * 50)

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": settings.SERVICE_NAME,
        "version": settings.VERSION
    }

# Recommendation endpoints
@app.post("/recommend")
async def get_recommendations(request: RecommendationRequest):
    """
    Get product recommendations
    
    - **user_id**: User ID for personalized recommendations
    - **product_id**: Product ID for similar product recommendations
    - **context**: Context ('cart', 'product_page', 'general')
    - **top_k**: Number of recommendations (default: 5)
    """
    try:
        recommendations = recommendation_service.get_recommendations(
            user_id=request.user_id,
            product_id=request.product_id,
            context=request.context,
            top_k=request.top_k
        )
        
        return {
            "recommendations": recommendations,
            "count": len(recommendations)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/recommend/user/{user_id}")
async def get_user_recommendations(user_id: int, top_k: int = 5):
    """Get personalized recommendations for a user"""
    try:
        recommendations = recommendation_service.get_recommendations(
            user_id=user_id,
            top_k=top_k
        )
        
        return {
            "user_id": user_id,
            "recommendations": recommendations,
            "count": len(recommendations)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/recommend/product/{product_id}")
async def get_similar_products(product_id: int, top_k: int = 5):
    """Get similar products to a given product"""
    try:
        similar_products = recommendation_service.get_similar_products(
            product_id=product_id,
            top_k=top_k
        )
        
        return {
            "product_id": product_id,
            "similar_products": similar_products,
            "count": len(similar_products)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/recommend/trending")
async def get_trending_products(top_k: int = 10):
    """Get trending products"""
    try:
        trending = recommendation_service.get_trending_products(top_k=top_k)
        
        return {
            "trending_products": trending,
            "count": len(trending)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Chatbot endpoints
@app.post("/chatbot/message", response_model=ChatbotResponse)
async def chatbot_message(request: ChatbotRequest):
    """
    Send message to chatbot and get response
    
    - **message**: User's message
    - **user_id**: User ID (optional)
    - **session_id**: Session ID for conversation context (optional)
    """
    if not chatbot_service:
        raise HTTPException(status_code=503, detail="Chatbot service not initialized")
    
    try:
        response = chatbot_service.process_message(
            message=request.message,
            user_id=request.user_id,
            session_id=request.session_id
        )
        
        return ChatbotResponse(
            reply=response['reply'],
            products=response['products'],
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/chatbot/history/{session_id}")
async def get_conversation_history(session_id: str):
    """Get conversation history for a session"""
    if not chatbot_service:
        raise HTTPException(status_code=503, detail="Chatbot service not initialized")
    
    try:
        history = chatbot_service.get_conversation_history(session_id)
        return {
            "session_id": session_id,
            "history": history,
            "count": len(history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/chatbot/history/{session_id}")
async def clear_conversation_history(session_id: str):
    """Clear conversation history for a session"""
    if not chatbot_service:
        raise HTTPException(status_code=503, detail="Chatbot service not initialized")
    
    try:
        chatbot_service.clear_conversation(session_id)
        return {"message": "Conversation history cleared", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Admin endpoints
@app.post("/admin/reinitialize")
async def reinitialize_system(background_tasks: BackgroundTasks):
    """Reinitialize the AI system (reload data)"""
    try:
        background_tasks.add_task(recommendation_service.initialize)
        return {"message": "Reinitialization started in background"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/admin/stats")
async def get_system_stats():
    """Get system statistics"""
    try:
        graph_stats = recommendation_service.knowledge_graph.get_stats()
        feedback_stats = feedback_service.get_feedback_stats()
        
        return {
            "knowledge_graph": graph_stats,
            "vector_store": {
                "total_products": len(recommendation_service.vector_store.product_ids)
            },
            "feedback": feedback_stats,
            "training": {
                "model_exists": training_service.model is not None,
                "history_count": len(training_service.training_history)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Training endpoints
@app.post("/admin/train")
async def train_model(request: TrainingRequest, background_tasks: BackgroundTasks):
    """
    Train LSTM recommendation model using order history
    
    - **epochs**: Number of training epochs (default: 10)
    - **batch_size**: Batch size (default: 32)
    - **learning_rate**: Learning rate (default: 0.001)
    """
    try:
        # Fetch order data
        orders = order_client.get_all_orders()
        
        if not orders:
            raise HTTPException(status_code=400, detail="No order data available for training")
        
        # Prepare training data
        sequences, targets = training_service.prepare_training_data_from_orders(orders)
        
        if not sequences:
            raise HTTPException(status_code=400, detail="Could not prepare training data from orders")
        
        # Start training in background
        def train_task():
            training_service.train_model(
                sequences=sequences,
                targets=targets,
                epochs=request.epochs,
                batch_size=request.batch_size,
                learning_rate=request.learning_rate
            )
        
        background_tasks.add_task(train_task)
        
        return {
            "message": "Training started in background",
            "training_samples": len(sequences),
            "epochs": request.epochs,
            "batch_size": request.batch_size
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/admin/training-status")
async def get_training_status():
    """Get training status and history"""
    try:
        return {
            "model_loaded": training_service.model is not None,
            "training_history": training_service.training_history,
            "total_trainings": len(training_service.training_history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/admin/load-model")
async def load_trained_model():
    """Load trained model from disk"""
    try:
        success = training_service.load_model()
        
        if success:
            return {"message": "Model loaded successfully"}
        else:
            raise HTTPException(status_code=404, detail="No trained model found")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Feedback endpoints
@app.post("/feedback")
async def record_feedback(request: FeedbackRequest):
    """
    Record user feedback for learning
    
    - **query**: User's original query
    - **product_ids**: Products that were recommended
    - **user_action**: What user did (clicked, purchased, ignored)
    - **product_id**: Which product user interacted with (optional)
    - **rating**: User rating 1-5 (optional)
    """
    try:
        # Convert product_ids to product objects (simplified)
        products = [{'id': pid} for pid in request.product_ids]
        
        feedback_service.record_feedback(
            query=request.query,
            products=products,
            user_action=request.user_action,
            product_id=request.product_id,
            rating=request.rating
        )
        
        return {
            "message": "Feedback recorded",
            "stats": feedback_service.get_feedback_stats()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/feedback/stats")
async def get_feedback_stats():
    """Get feedback statistics"""
    try:
        return feedback_service.get_feedback_stats()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "service": settings.SERVICE_NAME,
        "version": settings.VERSION,
        "description": "AI-powered product recommendation and consultation service",
        "endpoints": {
            "health": "/health",
            "recommendations": "/recommend",
            "chatbot": "/chatbot/message",
            "docs": "/docs"
        }
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8006,
        reload=True
    )

# A/B Testing endpoints
@app.post("/ab-test/create")
async def create_ab_test(request: ABTestRequest):
    """
    Create a new A/B test experiment
    
    - **name**: Experiment name
    - **description**: Experiment description
    - **variants**: Dict of variant configurations
    - **traffic_split**: Traffic allocation per variant
    - **success_metric**: Metric to optimize
    - **min_sample_size**: Minimum samples before declaring winner
    """
    try:
        experiment = ab_testing_service.create_experiment(
            name=request.name,
            description=request.description,
            variants=request.variants,
            traffic_split=request.traffic_split,
            success_metric=request.success_metric,
            min_sample_size=request.min_sample_size
        )
        
        return {
            "message": "Experiment created successfully",
            "experiment": experiment
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/ab-test/experiments")
async def get_experiments():
    """Get all active A/B test experiments"""
    try:
        active = ab_testing_service.get_active_experiments()
        completed = ab_testing_service.get_completed_experiments()
        
        return {
            "active_experiments": active,
            "completed_experiments": completed,
            "total_active": len(active),
            "total_completed": len(completed)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/ab-test/experiment/{experiment_name}")
async def get_experiment_results(experiment_name: str):
    """Get results for a specific experiment"""
    try:
        results = ab_testing_service.get_experiment_results(experiment_name)
        significance = ab_testing_service.check_statistical_significance(experiment_name)
        
        return {
            "experiment_name": experiment_name,
            "results": results,
            "significance": significance
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@app.post("/ab-test/event")
async def record_ab_test_event(request: ABTestEventRequest):
    """
    Record an A/B test event
    
    - **experiment_name**: Name of experiment
    - **variant**: Variant name
    - **event_type**: Type of event (impression, click, purchase)
    - **revenue**: Revenue amount (for purchase events)
    - **rating**: User rating (optional)
    """
    try:
        if request.event_type == 'impression':
            ab_testing_service.record_impression(request.experiment_name, request.variant)
        elif request.event_type == 'click':
            ab_testing_service.record_click(request.experiment_name, request.variant)
        elif request.event_type == 'purchase':
            ab_testing_service.record_purchase(
                request.experiment_name, 
                request.variant, 
                request.revenue or 0.0
            )
        else:
            raise ValueError(f"Invalid event type: {request.event_type}")
        
        if request.rating:
            ab_testing_service.record_rating(request.experiment_name, request.variant, request.rating)
        
        return {"message": "Event recorded successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/ab-test/complete/{experiment_name}")
async def complete_experiment(experiment_name: str, winner: str):
    """
    Complete an experiment and set winner
    
    - **experiment_name**: Name of experiment
    - **winner**: Winning variant name
    """
    try:
        result = ab_testing_service.complete_experiment(experiment_name, winner)
        
        # Update recommendation service weights
        optimal_weights = ab_testing_service.get_optimal_weights()
        recommendation_service.weights = optimal_weights
        
        return {
            "message": "Experiment completed successfully",
            "result": result,
            "new_weights": optimal_weights
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/ab-test/optimal-weights")
async def get_optimal_weights():
    """Get optimal recommendation weights from A/B tests"""
    try:
        weights = ab_testing_service.get_optimal_weights()
        return {
            "optimal_weights": weights,
            "current_weights": recommendation_service.weights
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Scheduler endpoints
@app.get("/scheduler/status")
async def get_scheduler_status():
    """Get scheduler status and task information"""
    try:
        if not retraining_scheduler:
            raise HTTPException(status_code=503, detail="Scheduler not initialized")
        
        status = retraining_scheduler.get_status()
        return status
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/scheduler/task/{task_name}/enable")
async def enable_scheduled_task(task_name: str):
    """Enable a scheduled task"""
    try:
        if not retraining_scheduler:
            raise HTTPException(status_code=503, detail="Scheduler not initialized")
        
        retraining_scheduler.scheduler.enable_task(task_name)
        return {"message": f"Task {task_name} enabled"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/scheduler/task/{task_name}/disable")
async def disable_scheduled_task(task_name: str):
    """Disable a scheduled task"""
    try:
        if not retraining_scheduler:
            raise HTTPException(status_code=503, detail="Scheduler not initialized")
        
        retraining_scheduler.scheduler.disable_task(task_name)
        return {"message": f"Task {task_name} disabled"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/scheduler/task/{task_name}/run")
async def run_scheduled_task_now(task_name: str):
    """Manually trigger a scheduled task immediately"""
    try:
        if not retraining_scheduler:
            raise HTTPException(status_code=503, detail="Scheduler not initialized")
        
        retraining_scheduler.scheduler.run_task_now(task_name)
        return {"message": f"Task {task_name} triggered"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/scheduler/history")
async def get_scheduler_history(task_name: Optional[str] = None, limit: int = 10):
    """
    Get scheduler execution history
    
    - **task_name**: Filter by task name (optional)
    - **limit**: Maximum number of records (default: 10)
    """
    try:
        if not retraining_scheduler:
            raise HTTPException(status_code=503, detail="Scheduler not initialized")
        
        history = retraining_scheduler.scheduler.get_task_history(task_name, limit)
        return {
            "history": history,
            "count": len(history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Neo4j Knowledge Graph endpoints
@app.get("/neo4j/status")
async def get_neo4j_status():
    """Check Neo4j connection status"""
    try:
        from models import Neo4jKnowledgeGraph
        
        # Check if using Neo4j
        if not settings.USE_NEO4J:
            return {
                "enabled": False,
                "message": "Neo4j is disabled, using in-memory graph"
            }
        
        # Check if knowledge_graph is Neo4j instance
        is_neo4j = isinstance(recommendation_service.knowledge_graph, Neo4jKnowledgeGraph)
        
        if is_neo4j and recommendation_service.knowledge_graph.driver:
            stats = recommendation_service.knowledge_graph.get_stats()
            return {
                "enabled": True,
                "connected": True,
                "uri": settings.NEO4J_URI,
                "stats": stats
            }
        else:
            return {
                "enabled": True,
                "connected": False,
                "message": "Neo4j connection failed, using fallback"
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/neo4j/rebuild")
async def rebuild_neo4j_graph(background_tasks: BackgroundTasks):
    """Rebuild Neo4j knowledge graph from orders"""
    try:
        from models import Neo4jKnowledgeGraph
        
        if not isinstance(recommendation_service.knowledge_graph, Neo4jKnowledgeGraph):
            raise HTTPException(
                status_code=400,
                detail="Neo4j is not enabled"
            )
        
        def rebuild_task():
            # Clear existing graph
            recommendation_service.knowledge_graph.clear_all()
            
            # Rebuild from orders
            orders = order_client.get_all_orders()
            recommendation_service.knowledge_graph.build_from_orders(orders)
        
        background_tasks.add_task(rebuild_task)
        
        return {
            "message": "Neo4j graph rebuild started in background"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/neo4j/clear")
async def clear_neo4j_graph():
    """Clear all data from Neo4j graph (use with caution!)"""
    try:
        from models import Neo4jKnowledgeGraph
        
        if not isinstance(recommendation_service.knowledge_graph, Neo4jKnowledgeGraph):
            raise HTTPException(
                status_code=400,
                detail="Neo4j is not enabled"
            )
        
        recommendation_service.knowledge_graph.clear_all()
        
        return {
            "message": "Neo4j graph cleared successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/neo4j/query")
async def execute_neo4j_query(query: str, parameters: Optional[Dict] = None):
    """
    Execute custom Cypher query
    
    - **query**: Cypher query string
    - **parameters**: Query parameters (optional)
    """
    try:
        from models import Neo4jKnowledgeGraph
        
        if not isinstance(recommendation_service.knowledge_graph, Neo4jKnowledgeGraph):
            raise HTTPException(
                status_code=400,
                detail="Neo4j is not enabled"
            )
        
        results = recommendation_service.knowledge_graph.execute_cypher(query, parameters)
        
        return {
            "results": results,
            "count": len(results)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/neo4j/user/{user_id}/history")
async def get_user_neo4j_history(user_id: int):
    """Get user's purchase history from Neo4j"""
    try:
        from models import Neo4jKnowledgeGraph
        
        if not isinstance(recommendation_service.knowledge_graph, Neo4jKnowledgeGraph):
            raise HTTPException(
                status_code=400,
                detail="Neo4j is not enabled"
            )
        
        product_ids = recommendation_service.knowledge_graph.get_user_purchase_history(user_id)
        
        # Fetch product details
        products = recommendation_service.product_client.get_products_by_ids(product_ids)
        
        return {
            "user_id": user_id,
            "products": products,
            "count": len(products)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/neo4j/product/{product_id}/bought-together")
async def get_neo4j_bought_together(product_id: int, top_k: int = 5):
    """Get products frequently bought together from Neo4j"""
    try:
        from models import Neo4jKnowledgeGraph
        
        if not isinstance(recommendation_service.knowledge_graph, Neo4jKnowledgeGraph):
            raise HTTPException(
                status_code=400,
                detail="Neo4j is not enabled"
            )
        
        items = recommendation_service.knowledge_graph.get_frequently_bought_together(product_id, top_k)
        
        # Fetch product details
        product_ids = [item['product_id'] for item in items]
        products = recommendation_service.product_client.get_products_by_ids(product_ids)
        
        # Add count to products
        for product in products:
            for item in items:
                if item['product_id'] == product['id']:
                    product['bought_together_count'] = item['count']
        
        return {
            "product_id": product_id,
            "bought_together": products,
            "count": len(products)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
