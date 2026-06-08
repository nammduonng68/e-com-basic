import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Service info
    SERVICE_NAME: str = "ai-service"
    VERSION: str = "1.0.0"
    
    # Other services URLs
    PRODUCT_SERVICE_URL: str = os.getenv("PRODUCT_SERVICE_URL", "http://product-service:8001")
    USER_SERVICE_URL: str = os.getenv("USER_SERVICE_URL", "http://user-service:8000")
    ORDER_SERVICE_URL: str = os.getenv("ORDER_SERVICE_URL", "http://order-service:8003")
    
    # AI Model settings
    EMBEDDING_MODEL: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
    LSTM_HIDDEN_DIM: int = 64
    LSTM_INPUT_DIM: int = 10
    
    # Recommendation settings
    TOP_K_RECOMMENDATIONS: int = 5
    
    # LLM Settings
    USE_LLM: bool = os.getenv("USE_LLM", "false").lower() == "true"
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic, local
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    ANTHROPIC_MODEL: str = os.getenv("ANTHROPIC_MODEL", "claude-3-haiku-20240307")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.7"))
    LLM_MAX_TOKENS: int = int(os.getenv("LLM_MAX_TOKENS", "500"))
    
    # Training Settings
    ENABLE_TRAINING: bool = os.getenv("ENABLE_TRAINING", "false").lower() == "true"
    MODEL_SAVE_PATH: str = os.getenv("MODEL_SAVE_PATH", "models/saved/lstm_model.pt")
    TRAINING_DATA_PATH: str = os.getenv("TRAINING_DATA_PATH", "data/training/")
    
    # Self-learning Settings
    ENABLE_FEEDBACK_LEARNING: bool = os.getenv("ENABLE_FEEDBACK_LEARNING", "true").lower() == "true"
    FEEDBACK_DB_PATH: str = os.getenv("FEEDBACK_DB_PATH", "data/feedback.json")
    AUTO_RETRAIN_THRESHOLD: int = int(os.getenv("AUTO_RETRAIN_THRESHOLD", "100"))
    
    # Scheduler Settings
    ENABLE_SCHEDULER: bool = os.getenv("ENABLE_SCHEDULER", "true").lower() == "true"
    DAILY_RETRAIN_TIME: str = os.getenv("DAILY_RETRAIN_TIME", "02:00")
    WEEKLY_RETRAIN_DAY: str = os.getenv("WEEKLY_RETRAIN_DAY", "sunday")
    WEEKLY_RETRAIN_TIME: str = os.getenv("WEEKLY_RETRAIN_TIME", "03:00")
    
    # A/B Testing Settings
    AB_TEST_CONFIG_PATH: str = os.getenv("AB_TEST_CONFIG_PATH", "data/ab_tests.json")
    
    # Neo4j Settings
    USE_NEO4J: bool = os.getenv("USE_NEO4J", "false").lower() == "true"
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://neo4j:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    
    # CORS
    CORS_ORIGINS: list = ["*"]
    
    class Config:
        env_file = ".env"

settings = Settings()
