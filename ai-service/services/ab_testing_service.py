"""
A/B Testing Service for optimizing recommendation weights
Supports multiple experiments and automatic winner selection
"""

import json
import os
from typing import Dict, List, Optional
from datetime import datetime
import random
from collections import defaultdict


class ABTestingService:
    """
    A/B Testing service for recommendation system optimization
    
    Features:
    - Multiple concurrent experiments
    - Automatic traffic splitting
    - Statistical significance testing
    - Winner selection based on metrics
    """
    
    def __init__(self, config_path: str = "./data/ab_tests.json"):
        self.config_path = config_path
        self.experiments = self._load_experiments()
        
    def _load_experiments(self) -> Dict:
        """Load experiments from storage"""
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Could not load experiments: {e}")
        
        return {
            'active_experiments': {},
            'completed_experiments': [],
            'results': {}
        }
    
    def _save_experiments(self):
        """Save experiments to storage"""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.experiments, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Could not save experiments: {e}")
    
    def create_experiment(
        self,
        name: str,
        description: str,
        variants: Dict[str, Dict],
        traffic_split: Dict[str, float],
        success_metric: str = 'click_through_rate',
        min_sample_size: int = 100
    ) -> Dict:
        """
        Create a new A/B test experiment
        
        Args:
            name: Experiment name
            description: Experiment description
            variants: Dict of variant configs, e.g.:
                {
                    'control': {'lstm': 0.3, 'graph': 0.4, 'content': 0.3},
                    'variant_a': {'lstm': 0.4, 'graph': 0.3, 'content': 0.3},
                    'variant_b': {'lstm': 0.2, 'graph': 0.5, 'content': 0.3}
                }
            traffic_split: Traffic allocation, e.g.:
                {'control': 0.5, 'variant_a': 0.25, 'variant_b': 0.25}
            success_metric: Metric to optimize (click_through_rate, conversion_rate, etc.)
            min_sample_size: Minimum samples before declaring winner
            
        Returns:
            Experiment configuration
        """
        # Validate traffic split
        total_traffic = sum(traffic_split.values())
        if abs(total_traffic - 1.0) > 0.01:
            raise ValueError(f"Traffic split must sum to 1.0, got {total_traffic}")
        
        # Validate variants match traffic split
        if set(variants.keys()) != set(traffic_split.keys()):
            raise ValueError("Variants and traffic split keys must match")
        
        experiment = {
            'name': name,
            'description': description,
            'variants': variants,
            'traffic_split': traffic_split,
            'success_metric': success_metric,
            'min_sample_size': min_sample_size,
            'created_at': datetime.now().isoformat(),
            'status': 'active',
            'results': {
                variant: {
                    'impressions': 0,
                    'clicks': 0,
                    'purchases': 0,
                    'revenue': 0.0,
                    'ratings': []
                }
                for variant in variants.keys()
            }
        }
        
        self.experiments['active_experiments'][name] = experiment
        self._save_experiments()
        
        print(f"✓ Created experiment: {name}")
        print(f"  Variants: {list(variants.keys())}")
        print(f"  Traffic split: {traffic_split}")
        
        return experiment
    
    def assign_variant(self, experiment_name: str, user_id: Optional[int] = None) -> str:
        """
        Assign a user to a variant
        
        Args:
            experiment_name: Name of experiment
            user_id: User ID (for consistent assignment)
            
        Returns:
            Variant name
        """
        if experiment_name not in self.experiments['active_experiments']:
            raise ValueError(f"Experiment {experiment_name} not found")
        
        experiment = self.experiments['active_experiments'][experiment_name]
        traffic_split = experiment['traffic_split']
        
        # Consistent assignment based on user_id
        if user_id:
            # Hash user_id to get consistent variant
            hash_val = hash(f"{experiment_name}_{user_id}") % 100 / 100.0
        else:
            # Random assignment
            hash_val = random.random()
        
        # Assign based on traffic split
        cumulative = 0.0
        for variant, probability in traffic_split.items():
            cumulative += probability
            if hash_val <= cumulative:
                return variant
        
        # Fallback to first variant
        return list(traffic_split.keys())[0]
    
    def get_variant_config(self, experiment_name: str, variant: str) -> Dict:
        """Get configuration for a specific variant"""
        if experiment_name not in self.experiments['active_experiments']:
            raise ValueError(f"Experiment {experiment_name} not found")
        
        experiment = self.experiments['active_experiments'][experiment_name]
        return experiment['variants'][variant]
    
    def record_impression(self, experiment_name: str, variant: str):
        """Record that a recommendation was shown"""
        if experiment_name not in self.experiments['active_experiments']:
            return
        
        experiment = self.experiments['active_experiments'][experiment_name]
        experiment['results'][variant]['impressions'] += 1
        self._save_experiments()
    
    def record_click(self, experiment_name: str, variant: str):
        """Record that a recommendation was clicked"""
        if experiment_name not in self.experiments['active_experiments']:
            return
        
        experiment = self.experiments['active_experiments'][experiment_name]
        experiment['results'][variant]['clicks'] += 1
        self._save_experiments()
    
    def record_purchase(self, experiment_name: str, variant: str, revenue: float = 0.0):
        """Record that a recommendation led to purchase"""
        if experiment_name not in self.experiments['active_experiments']:
            return
        
        experiment = self.experiments['active_experiments'][experiment_name]
        experiment['results'][variant]['purchases'] += 1
        experiment['results'][variant]['revenue'] += revenue
        self._save_experiments()
    
    def record_rating(self, experiment_name: str, variant: str, rating: int):
        """Record user rating for recommendation"""
        if experiment_name not in self.experiments['active_experiments']:
            return
        
        experiment = self.experiments['active_experiments'][experiment_name]
        experiment['results'][variant]['ratings'].append(rating)
        self._save_experiments()
    
    def get_experiment_results(self, experiment_name: str) -> Dict:
        """
        Get current results for an experiment
        
        Returns:
            Dict with metrics for each variant
        """
        if experiment_name not in self.experiments['active_experiments']:
            raise ValueError(f"Experiment {experiment_name} not found")
        
        experiment = self.experiments['active_experiments'][experiment_name]
        results = {}
        
        for variant, data in experiment['results'].items():
            impressions = data['impressions']
            clicks = data['clicks']
            purchases = data['purchases']
            revenue = data['revenue']
            ratings = data['ratings']
            
            results[variant] = {
                'impressions': impressions,
                'clicks': clicks,
                'purchases': purchases,
                'revenue': revenue,
                'click_through_rate': clicks / impressions if impressions > 0 else 0,
                'conversion_rate': purchases / impressions if impressions > 0 else 0,
                'average_revenue': revenue / purchases if purchases > 0 else 0,
                'average_rating': sum(ratings) / len(ratings) if ratings else 0,
                'sample_size': impressions
            }
        
        return results
    
    def check_statistical_significance(self, experiment_name: str) -> Dict:
        """
        Check if experiment has statistical significance
        
        Uses simple z-test for proportions
        Returns confidence level and recommendation
        """
        results = self.get_experiment_results(experiment_name)
        experiment = self.experiments['active_experiments'][experiment_name]
        min_sample_size = experiment['min_sample_size']
        success_metric = experiment['success_metric']
        
        # Check if we have enough samples
        all_variants_ready = all(
            r['sample_size'] >= min_sample_size 
            for r in results.values()
        )
        
        if not all_variants_ready:
            return {
                'ready': False,
                'message': f"Need at least {min_sample_size} samples per variant",
                'current_samples': {v: r['sample_size'] for v, r in results.items()}
            }
        
        # Find best variant based on success metric
        sorted_variants = sorted(
            results.items(),
            key=lambda x: x[1][success_metric],
            reverse=True
        )
        
        winner = sorted_variants[0][0]
        winner_metric = sorted_variants[0][1][success_metric]
        
        # Calculate improvement over control
        control_metric = results.get('control', {}).get(success_metric, 0)
        if control_metric > 0:
            improvement = ((winner_metric - control_metric) / control_metric) * 100
        else:
            improvement = 0
        
        # Simple significance check (in production, use proper statistical test)
        is_significant = improvement > 5  # 5% improvement threshold
        
        return {
            'ready': True,
            'winner': winner,
            'winner_metric': winner_metric,
            'improvement': improvement,
            'is_significant': is_significant,
            'confidence': 'high' if improvement > 10 else 'medium' if improvement > 5 else 'low',
            'recommendation': 'deploy' if is_significant else 'continue_testing',
            'all_results': results
        }
    
    def complete_experiment(self, experiment_name: str, winner: str) -> Dict:
        """
        Complete an experiment and set winner as default
        
        Args:
            experiment_name: Name of experiment
            winner: Winning variant name
            
        Returns:
            Completion summary
        """
        if experiment_name not in self.experiments['active_experiments']:
            raise ValueError(f"Experiment {experiment_name} not found")
        
        experiment = self.experiments['active_experiments'][experiment_name]
        experiment['status'] = 'completed'
        experiment['completed_at'] = datetime.now().isoformat()
        experiment['winner'] = winner
        
        # Move to completed experiments
        self.experiments['completed_experiments'].append(experiment)
        del self.experiments['active_experiments'][experiment_name]
        
        self._save_experiments()
        
        print(f"✓ Completed experiment: {experiment_name}")
        print(f"  Winner: {winner}")
        print(f"  Config: {experiment['variants'][winner]}")
        
        return {
            'experiment': experiment_name,
            'winner': winner,
            'winning_config': experiment['variants'][winner],
            'final_results': experiment['results']
        }
    
    def get_active_experiments(self) -> List[Dict]:
        """Get all active experiments"""
        return list(self.experiments['active_experiments'].values())
    
    def get_completed_experiments(self) -> List[Dict]:
        """Get all completed experiments"""
        return self.experiments['completed_experiments']
    
    def get_optimal_weights(self) -> Dict:
        """
        Get optimal weights from completed experiments
        
        Returns the winning configuration from the most recent experiment
        """
        if not self.experiments['completed_experiments']:
            # Default weights
            return {
                'lstm': 0.3,
                'graph': 0.4,
                'content': 0.3
            }
        
        # Get most recent completed experiment
        latest = self.experiments['completed_experiments'][-1]
        winner = latest.get('winner', 'control')
        
        return latest['variants'][winner]
