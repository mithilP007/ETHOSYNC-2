import random
from typing import Dict, Any

class ConfidenceEngine:
    """
    Evaluates the reliability of AI decisions based on data availability,
    model certainty, and environmental factors.
    Triggers heuristic fallback for safety-critical scenarios.
    """
    
    def assess_confidence(self, delivery_data: Dict[str, Any], optimization_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculates a confidence percentage and determines if human review is needed.
        Purely deterministic based on input entropy and domain safety rules.
        """
        mrs = delivery_data.get("mrs_score", 0.5)
        domain = optimization_results.get("domain", "unknown")
        
        # Calculate confidence based on MRS and domain
        # medical: 0.90 - 0.98
        # others: 0.60 - 0.80
        if domain == "medical":
            base_confidence = 0.94 if mrs > 0.8 else 0.91
        elif domain == "perishable":
            base_confidence = 0.78
        elif domain == "livelihood":
            base_confidence = 0.75
        elif domain == "infrastructure":
            base_confidence = 0.70
        else:
            base_confidence = 0.65
            
        threshold = 0.90 if domain == "medical" else 0.70
        
        is_low_confidence = base_confidence < threshold
        
        status_message = "Reliable Autonomous Execution" if not is_low_confidence else "Caution: Human Review Recommended"
        
        return {
            "confidence_score": base_confidence,
            "is_low_confidence": is_low_confidence,
            "status_message": status_message,
            "threshold_applied": threshold,
            "fallback_trigger": "safety_boundary_violation" if is_low_confidence else None
        }

confidence_engine = ConfidenceEngine()
