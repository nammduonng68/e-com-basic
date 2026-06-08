"""
Scheduler Service for periodic model retraining
Alternative to Airflow for simpler deployment
"""

import schedule
import time
import threading
from datetime import datetime
from typing import Callable, Dict, List
import json
import os


class SchedulerService:
    """
    Background scheduler for periodic tasks
    
    Features:
    - Cron-like scheduling
    - Task history tracking
    - Error handling and retry
    - Status monitoring
    """
    
    def __init__(self, history_path: str = "./data/scheduler_history.json"):
        self.history_path = history_path
        self.tasks = {}
        self.history = self._load_history()
        self.running = False
        self.thread = None
        
    def _load_history(self) -> List[Dict]:
        """Load task execution history"""
        try:
            if os.path.exists(self.history_path):
                with open(self.history_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Could not load scheduler history: {e}")
        return []
    
    def _save_history(self):
        """Save task execution history"""
        try:
            os.makedirs(os.path.dirname(self.history_path), exist_ok=True)
            # Keep only last 100 executions
            recent_history = self.history[-100:]
            with open(self.history_path, 'w', encoding='utf-8') as f:
                json.dump(recent_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Could not save scheduler history: {e}")
    
    def add_daily_task(
        self,
        task_name: str,
        task_func: Callable,
        time_str: str = "02:00",
        enabled: bool = True
    ):
        """
        Add a daily scheduled task
        
        Args:
            task_name: Unique task name
            task_func: Function to execute
            time_str: Time in HH:MM format (24-hour)
            enabled: Whether task is enabled
        """
        def wrapped_task():
            self._execute_task(task_name, task_func)
        
        schedule.every().day.at(time_str).do(wrapped_task)
        
        self.tasks[task_name] = {
            'name': task_name,
            'schedule': f"daily at {time_str}",
            'enabled': enabled,
            'last_run': None,
            'last_status': None,
            'run_count': 0
        }
        
        print(f"✓ Scheduled task: {task_name} - daily at {time_str}")
    
    def add_weekly_task(
        self,
        task_name: str,
        task_func: Callable,
        day: str = "monday",
        time_str: str = "02:00",
        enabled: bool = True
    ):
        """
        Add a weekly scheduled task
        
        Args:
            task_name: Unique task name
            task_func: Function to execute
            day: Day of week (monday, tuesday, etc.)
            time_str: Time in HH:MM format
            enabled: Whether task is enabled
        """
        def wrapped_task():
            self._execute_task(task_name, task_func)
        
        day_schedule = getattr(schedule.every(), day.lower())
        day_schedule.at(time_str).do(wrapped_task)
        
        self.tasks[task_name] = {
            'name': task_name,
            'schedule': f"weekly on {day} at {time_str}",
            'enabled': enabled,
            'last_run': None,
            'last_status': None,
            'run_count': 0
        }
        
        print(f"✓ Scheduled task: {task_name} - weekly on {day} at {time_str}")
    
    def add_interval_task(
        self,
        task_name: str,
        task_func: Callable,
        hours: int = 24,
        enabled: bool = True
    ):
        """
        Add a task that runs every N hours
        
        Args:
            task_name: Unique task name
            task_func: Function to execute
            hours: Interval in hours
            enabled: Whether task is enabled
        """
        def wrapped_task():
            self._execute_task(task_name, task_func)
        
        schedule.every(hours).hours.do(wrapped_task)
        
        self.tasks[task_name] = {
            'name': task_name,
            'schedule': f"every {hours} hours",
            'enabled': enabled,
            'last_run': None,
            'last_status': None,
            'run_count': 0
        }
        
        print(f"✓ Scheduled task: {task_name} - every {hours} hours")
    
    def _execute_task(self, task_name: str, task_func: Callable):
        """Execute a scheduled task with error handling"""
        if not self.tasks[task_name]['enabled']:
            print(f"⊘ Task {task_name} is disabled, skipping")
            return
        
        start_time = datetime.now()
        print(f"\n{'='*50}")
        print(f"⚙ Executing scheduled task: {task_name}")
        print(f"Started at: {start_time.isoformat()}")
        print(f"{'='*50}")
        
        try:
            # Execute task
            result = task_func()
            
            # Record success
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            self.tasks[task_name]['last_run'] = end_time.isoformat()
            self.tasks[task_name]['last_status'] = 'success'
            self.tasks[task_name]['run_count'] += 1
            
            self.history.append({
                'task_name': task_name,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'status': 'success',
                'result': str(result) if result else None
            })
            
            print(f"✓ Task {task_name} completed successfully")
            print(f"Duration: {duration:.2f} seconds")
            print(f"{'='*50}\n")
            
        except Exception as e:
            # Record failure
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            
            self.tasks[task_name]['last_run'] = end_time.isoformat()
            self.tasks[task_name]['last_status'] = 'failed'
            
            self.history.append({
                'task_name': task_name,
                'start_time': start_time.isoformat(),
                'end_time': end_time.isoformat(),
                'duration_seconds': duration,
                'status': 'failed',
                'error': str(e)
            })
            
            print(f"✗ Task {task_name} failed: {e}")
            print(f"{'='*50}\n")
        
        finally:
            self._save_history()
    
    def start(self):
        """Start the scheduler in background thread"""
        if self.running:
            print("⚠ Scheduler already running")
            return
        
        self.running = True
        
        def run_scheduler():
            print("✓ Scheduler started")
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
            print("✓ Scheduler stopped")
        
        self.thread = threading.Thread(target=run_scheduler, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop the scheduler"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
    
    def enable_task(self, task_name: str):
        """Enable a task"""
        if task_name in self.tasks:
            self.tasks[task_name]['enabled'] = True
            print(f"✓ Enabled task: {task_name}")
    
    def disable_task(self, task_name: str):
        """Disable a task"""
        if task_name in self.tasks:
            self.tasks[task_name]['enabled'] = False
            print(f"✓ Disabled task: {task_name}")
    
    def get_task_status(self, task_name: str) -> Dict:
        """Get status of a specific task"""
        if task_name not in self.tasks:
            raise ValueError(f"Task {task_name} not found")
        
        return self.tasks[task_name]
    
    def get_all_tasks(self) -> Dict:
        """Get status of all tasks"""
        return self.tasks
    
    def get_task_history(self, task_name: str = None, limit: int = 10) -> List[Dict]:
        """
        Get execution history
        
        Args:
            task_name: Filter by task name (optional)
            limit: Maximum number of records
            
        Returns:
            List of execution records
        """
        history = self.history
        
        if task_name:
            history = [h for h in history if h['task_name'] == task_name]
        
        return history[-limit:]
    
    def run_task_now(self, task_name: str):
        """Manually trigger a task immediately"""
        if task_name not in self.tasks:
            raise ValueError(f"Task {task_name} not found")
        
        # Find the scheduled job
        for job in schedule.jobs:
            if job.job_func.__name__ == 'wrapped_task':
                # Run it immediately
                job.run()
                break


class ModelRetrainingScheduler:
    """
    Specialized scheduler for model retraining tasks
    """
    
    def __init__(self, training_service, order_client):
        self.training_service = training_service
        self.order_client = order_client
        self.scheduler = SchedulerService()
    
    def setup_default_schedule(self):
        """Setup default retraining schedule"""
        
        # Daily retraining at 2 AM
        self.scheduler.add_daily_task(
            task_name="daily_model_retrain",
            task_func=self._retrain_model,
            time_str="02:00",
            enabled=True
        )
        
        # Weekly full retraining on Sunday at 3 AM
        self.scheduler.add_weekly_task(
            task_name="weekly_full_retrain",
            task_func=self._full_retrain,
            day="sunday",
            time_str="03:00",
            enabled=True
        )
        
        print("✓ Default retraining schedule configured")
    
    def _retrain_model(self):
        """Incremental model retraining"""
        print("Starting incremental model retraining...")
        
        # Fetch recent orders
        orders = self.order_client.get_all_orders()
        
        if not orders or len(orders) < 10:
            print("⚠ Not enough orders for retraining")
            return {'status': 'skipped', 'reason': 'insufficient_data'}
        
        # Prepare training data
        sequences, targets = self.training_service.prepare_training_data_from_orders(orders)
        
        if not sequences:
            print("⚠ Could not prepare training data")
            return {'status': 'skipped', 'reason': 'no_sequences'}
        
        # Train model (fewer epochs for incremental)
        history = self.training_service.train_model(
            sequences=sequences,
            targets=targets,
            epochs=5,
            batch_size=32,
            learning_rate=0.001
        )
        
        return {
            'status': 'success',
            'type': 'incremental',
            'samples': len(sequences),
            'final_loss': history['losses'][-1],
            'final_accuracy': history['accuracies'][-1]
        }
    
    def _full_retrain(self):
        """Full model retraining from scratch"""
        print("Starting full model retraining...")
        
        # Fetch all orders
        orders = self.order_client.get_all_orders()
        
        if not orders or len(orders) < 20:
            print("⚠ Not enough orders for full retraining")
            return {'status': 'skipped', 'reason': 'insufficient_data'}
        
        # Prepare training data
        sequences, targets = self.training_service.prepare_training_data_from_orders(orders)
        
        if not sequences:
            print("⚠ Could not prepare training data")
            return {'status': 'skipped', 'reason': 'no_sequences'}
        
        # Train model (more epochs for full retrain)
        history = self.training_service.train_model(
            sequences=sequences,
            targets=targets,
            epochs=20,
            batch_size=32,
            learning_rate=0.001
        )
        
        return {
            'status': 'success',
            'type': 'full',
            'samples': len(sequences),
            'final_loss': history['losses'][-1],
            'final_accuracy': history['accuracies'][-1]
        }
    
    def start(self):
        """Start the retraining scheduler"""
        self.scheduler.start()
    
    def stop(self):
        """Stop the retraining scheduler"""
        self.scheduler.stop()
    
    def get_status(self) -> Dict:
        """Get scheduler status"""
        return {
            'running': self.scheduler.running,
            'tasks': self.scheduler.get_all_tasks(),
            'recent_history': self.scheduler.get_task_history(limit=5)
        }
