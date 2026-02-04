from datetime import datetime
from typing import Dict, Any, List
import json
import logging
import os

logger = logging.getLogger(__name__)

class LearningLogger:
    """
    Logs decisions, scores, and outcomes to enable future RL training 
    and ethical transparency audits.
    """
    def __init__(self, log_dir: str = "logs/ai"):
        self.log_dir = log_dir
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

    def log_decision(self, delivery_id: int, decision_data: Dict[str, Any]):
        """
        Logs a single logistics decision.
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "delivery_id": delivery_id,
            "data": decision_data
        }
        
        filename = f"{self.log_dir}/decision_log_{datetime.now().strftime('%Y%m%d')}.json"
        
        # Append to daily log file
        try:
            with open(filename, "a") as f:
                f.write(json.dumps(log_entry) + "\n")
        except Exception as e:
            logger.error(f"Failed to log decision: {e}")

    def log_outcome(self, delivery_id: int, success: bool, delay_mins: float):
        """
        Logs the outcome of a delivery to calculate final rewards.
        """
        outcome_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "delivery_id": delivery_id,
            "success": success,
            "delay_mins": delay_mins
        }
        
        filename = f"{self.log_dir}/outcome_log_{datetime.now().strftime('%Y%m%d')}.json"
        
        try:
            with open(filename, "a") as f:
                f.write(json.dumps(outcome_entry) + "\n")
        except Exception as e:
            logger.error(f"Failed to log outcome: {e}")

learning_logger = LearningLogger()
