"""
Training Service for LSTM Model
Handles data preparation, training, and model persistence
"""

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
from typing import List, Dict, Tuple
import json
import os
from datetime import datetime

from models import LSTMRecommender
from config import settings


class UserSequenceDataset(Dataset):
    """Dataset for user interaction sequences"""
    
    def __init__(self, sequences: List[List[int]], targets: List[int], max_seq_len: int = 10):
        """
        Args:
            sequences: List of product ID sequences
            targets: List of target product IDs (next product)
            max_seq_len: Maximum sequence length
        """
        self.sequences = sequences
        self.targets = targets
        self.max_seq_len = max_seq_len
        
    def __len__(self):
        return len(self.sequences)
    
    def __getitem__(self, idx):
        sequence = self.sequences[idx]
        target = self.targets[idx]
        
        # Pad or truncate sequence
        if len(sequence) < self.max_seq_len:
            # Pad with zeros
            padded = [0] * (self.max_seq_len - len(sequence)) + sequence
        else:
            # Take last max_seq_len items
            padded = sequence[-self.max_seq_len:]
        
        # Convert to tensor (simple one-hot encoding)
        # In production, use proper embeddings
        seq_tensor = torch.FloatTensor(padded).unsqueeze(1).repeat(1, settings.LSTM_INPUT_DIM)
        target_tensor = torch.LongTensor([target])
        
        return seq_tensor, target_tensor


class LSTMTrainingService:
    """Service for training LSTM recommendation model"""
    
    def __init__(self):
        self.model = None
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model_save_path = settings.MODEL_SAVE_PATH
        self.training_history = []
        
    def prepare_training_data_from_orders(self, orders: List[Dict]) -> Tuple[List, List]:
        """
        Prepare training data from order history
        
        Args:
            orders: List of orders with items
            
        Returns:
            Tuple of (sequences, targets)
        """
        user_sequences = {}
        
        # Group orders by user and sort by time
        for order in orders:
            user_id = order.get('user')
            if not user_id:
                continue
                
            if user_id not in user_sequences:
                user_sequences[user_id] = []
            
            # Extract product IDs from order items
            for item in order.get('items', []):
                product_id = item.get('product_id') or item.get('product')
                if product_id:
                    user_sequences[user_id].append(product_id)
        
        # Create sequences and targets
        sequences = []
        targets = []
        
        for user_id, products in user_sequences.items():
            if len(products) < 2:
                continue
            
            # Create sliding window sequences
            for i in range(1, len(products)):
                seq = products[:i]
                target = products[i]
                sequences.append(seq)
                targets.append(target)
        
        print(f"Prepared {len(sequences)} training sequences from {len(user_sequences)} users")
        return sequences, targets
    
    def train_model(
        self, 
        sequences: List[List[int]], 
        targets: List[int],
        epochs: int = 10,
        batch_size: int = 32,
        learning_rate: float = 0.001
    ) -> Dict:
        """
        Train LSTM model
        
        Args:
            sequences: Training sequences
            targets: Target products
            epochs: Number of training epochs
            batch_size: Batch size
            learning_rate: Learning rate
            
        Returns:
            Training history
        """
        if not sequences or not targets:
            print("✗ No training data available")
            return {'error': 'No training data'}
        
        print(f"\n{'='*50}")
        print(f"Starting LSTM Model Training")
        print(f"{'='*50}")
        print(f"Training samples: {len(sequences)}")
        print(f"Epochs: {epochs}")
        print(f"Batch size: {batch_size}")
        print(f"Device: {self.device}")
        print(f"{'='*50}\n")
        
        # Create dataset and dataloader
        dataset = UserSequenceDataset(sequences, targets)
        dataloader = DataLoader(dataset, batch_size=batch_size, shuffle=True)
        
        # Initialize model
        num_products = max(max(seq) for seq in sequences if seq) + 1
        self.model = LSTMRecommender(
            input_dim=settings.LSTM_INPUT_DIM,
            hidden_dim=settings.LSTM_HIDDEN_DIM,
            output_dim=num_products
        ).to(self.device)
        
        # Loss and optimizer
        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=learning_rate)
        
        # Training loop
        history = {
            'epochs': [],
            'losses': [],
            'accuracies': []
        }
        
        for epoch in range(epochs):
            self.model.train()
            epoch_loss = 0
            correct = 0
            total = 0
            
            for batch_idx, (sequences_batch, targets_batch) in enumerate(dataloader):
                sequences_batch = sequences_batch.to(self.device)
                targets_batch = targets_batch.to(self.device).squeeze()
                
                # Forward pass
                outputs = self.model(sequences_batch)
                loss = criterion(outputs, targets_batch)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                # Statistics
                epoch_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                total += targets_batch.size(0)
                correct += (predicted == targets_batch).sum().item()
            
            # Calculate metrics
            avg_loss = epoch_loss / len(dataloader)
            accuracy = 100 * correct / total
            
            history['epochs'].append(epoch + 1)
            history['losses'].append(avg_loss)
            history['accuracies'].append(accuracy)
            
            print(f"Epoch [{epoch+1}/{epochs}] - Loss: {avg_loss:.4f}, Accuracy: {accuracy:.2f}%")
        
        # Save model
        self._save_model()
        
        # Save training history
        self.training_history.append({
            'timestamp': datetime.now().isoformat(),
            'epochs': epochs,
            'final_loss': history['losses'][-1],
            'final_accuracy': history['accuracies'][-1],
            'num_samples': len(sequences)
        })
        
        print(f"\n{'='*50}")
        print(f"✓ Training completed!")
        print(f"Final Loss: {history['losses'][-1]:.4f}")
        print(f"Final Accuracy: {history['accuracies'][-1]:.2f}%")
        print(f"Model saved to: {self.model_save_path}")
        print(f"{'='*50}\n")
        
        return history
    
    def _save_model(self):
        """Save trained model to disk"""
        try:
            os.makedirs(os.path.dirname(self.model_save_path), exist_ok=True)
            torch.save(self.model.state_dict(), self.model_save_path)
            
            # Save training history
            history_path = self.model_save_path.replace('.pt', '_history.json')
            with open(history_path, 'w') as f:
                json.dump(self.training_history, f, indent=2)
                
            print(f"✓ Model saved to {self.model_save_path}")
        except Exception as e:
            print(f"✗ Failed to save model: {e}")
    
    def load_model(self) -> bool:
        """Load trained model from disk"""
        try:
            if not os.path.exists(self.model_save_path):
                print(f"⚠ No saved model found at {self.model_save_path}")
                return False
            
            # Need to know output_dim to load model
            # For now, use a default
            self.model = LSTMRecommender(
                input_dim=settings.LSTM_INPUT_DIM,
                hidden_dim=settings.LSTM_HIDDEN_DIM,
                output_dim=100  # Default, should be stored in metadata
            ).to(self.device)
            
            self.model.load_state_dict(torch.load(self.model_save_path, map_location=self.device))
            self.model.eval()
            
            print(f"✓ Model loaded from {self.model_save_path}")
            return True
        except Exception as e:
            print(f"✗ Failed to load model: {e}")
            return False
    
    def evaluate_model(self, test_sequences: List[List[int]], test_targets: List[int]) -> Dict:
        """
        Evaluate model on test data
        
        Args:
            test_sequences: Test sequences
            test_targets: Test targets
            
        Returns:
            Evaluation metrics
        """
        if not self.model:
            return {'error': 'No model loaded'}
        
        self.model.eval()
        dataset = UserSequenceDataset(test_sequences, test_targets)
        dataloader = DataLoader(dataset, batch_size=32, shuffle=False)
        
        correct = 0
        total = 0
        top5_correct = 0
        
        with torch.no_grad():
            for sequences_batch, targets_batch in dataloader:
                sequences_batch = sequences_batch.to(self.device)
                targets_batch = targets_batch.to(self.device).squeeze()
                
                outputs = self.model(sequences_batch)
                
                # Top-1 accuracy
                _, predicted = torch.max(outputs.data, 1)
                total += targets_batch.size(0)
                correct += (predicted == targets_batch).sum().item()
                
                # Top-5 accuracy
                _, top5_pred = torch.topk(outputs.data, 5, dim=1)
                for i, target in enumerate(targets_batch):
                    if target in top5_pred[i]:
                        top5_correct += 1
        
        return {
            'accuracy': 100 * correct / total,
            'top5_accuracy': 100 * top5_correct / total,
            'total_samples': total
        }
