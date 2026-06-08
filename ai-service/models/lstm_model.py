import torch
import torch.nn as nn
import numpy as np
from typing import List

class LSTMRecommender(nn.Module):
    """
    LSTM Model for sequence-based product recommendation
    Predicts next product based on user's interaction history
    """
    def __init__(self, input_dim=10, hidden_dim=64, output_dim=100, num_layers=2):
        super(LSTMRecommender, self).__init__()
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        # LSTM layer
        self.lstm = nn.LSTM(
            input_dim, 
            hidden_dim, 
            num_layers=num_layers,
            batch_first=True,
            dropout=0.2 if num_layers > 1 else 0
        )
        
        # Fully connected layers
        self.fc1 = nn.Linear(hidden_dim, hidden_dim // 2)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(0.2)
        self.fc2 = nn.Linear(hidden_dim // 2, output_dim)
        
    def forward(self, x):
        """
        Forward pass
        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_dim)
        Returns:
            Output tensor of shape (batch_size, output_dim)
        """
        # LSTM forward
        lstm_out, (hidden, cell) = self.lstm(x)
        
        # Take the output from the last time step
        last_output = lstm_out[:, -1, :]
        
        # Fully connected layers
        out = self.fc1(last_output)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        
        return out
    
    def predict_next_products(self, sequence: List[int], top_k: int = 5) -> List[int]:
        """
        Predict top-k next products based on interaction sequence
        
        Args:
            sequence: List of product IDs representing user's interaction history
            top_k: Number of recommendations to return
            
        Returns:
            List of recommended product IDs
        """
        self.eval()
        with torch.no_grad():
            # Convert sequence to tensor
            # In real implementation, you would encode product IDs properly
            # For now, we'll use a simple encoding
            x = torch.randn(1, len(sequence), 10)  # Dummy encoding
            
            # Get predictions
            output = self.forward(x)
            
            # Get top-k predictions
            _, top_indices = torch.topk(output, top_k, dim=1)
            
            return top_indices[0].tolist()


class LSTMModelManager:
    """Manager class for LSTM model operations"""
    
    def __init__(self, model_path: str = None):
        self.model = LSTMRecommender()
        self.model_path = model_path
        
        # Load pre-trained model if available
        if model_path:
            try:
                self.model.load_state_dict(torch.load(model_path))
                print(f"Loaded LSTM model from {model_path}")
            except Exception as e:
                print(f"Could not load model: {e}. Using untrained model.")
    
    def get_recommendations(self, user_history: List[int], top_k: int = 5) -> List[int]:
        """
        Get product recommendations based on user history
        
        Args:
            user_history: List of product IDs user has interacted with
            top_k: Number of recommendations
            
        Returns:
            List of recommended product IDs
        """
        if not user_history:
            # Return random recommendations if no history
            return list(range(1, top_k + 1))
        
        return self.model.predict_next_products(user_history, top_k)
    
    def train_model(self, training_data, epochs: int = 10):
        """
        Train the LSTM model
        This is a placeholder - in production, you'd implement proper training
        """
        self.model.train()
        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=0.001)
        
        # Training loop would go here
        print("Training LSTM model...")
        # ... training code ...
        
        # Save model
        if self.model_path:
            torch.save(self.model.state_dict(), self.model_path)
            print(f"Model saved to {self.model_path}")
