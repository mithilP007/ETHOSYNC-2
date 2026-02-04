from typing import Dict, Any, List, Optional
from enum import Enum
import logging
from datetime import datetime
from ai.learning_logger import learning_logger

logger = logging.getLogger(__name__)


class OverrideReason(Enum):
    """Predefined override reasons for categorization and learning."""
    INCORRECT_PRODUCT_CLASSIFICATION = "incorrect_product_classification"
    MISSING_URGENCY_CONTEXT = "missing_urgency_context"
    SPECIAL_CUSTOMER_SITUATION = "special_customer_situation"
    OPERATIONAL_CONSTRAINT = "operational_constraint"
    ETHICAL_DISAGREEMENT = "ethical_disagreement"
    DATA_QUALITY_ISSUE = "data_quality_issue"
    SAFETY_CONCERN = "safety_concern"
    OTHER = "other"


class OverrideHandler:
    """
    Handles human-in-the-loop corrections to AI decisions.
    Enables iterative learning while protecting core ethical rules.
    
    CRITICAL: Core ethical rules (hierarchy) CANNOT be modified by overrides.
    Only operational parameters can be adjusted based on feedback.
    """
    
    # Components that CAN be retrained based on overrides (low-risk)
    TRAINABLE_COMPONENTS = [
        "product_classifier",      # Product category inference
        "urgency_estimator",       # Time sensitivity estimation
        "regional_weight_adjuster" # Regional context weights
    ]
    
    # Components that CANNOT be modified (high-risk, core ethics)
    PROTECTED_COMPONENTS = [
        "ethical_hierarchy",       # Life > Health > Livelihood > etc
        "emergency_filter_rules",  # Life-safety symbolic rules
        "confidence_thresholds"    # Human review triggers
    ]
    
    def __init__(self):
        self.override_log: List[Dict[str, Any]] = []
        self.reason_stats: Dict[str, int] = {r.value: 0 for r in OverrideReason}
        logger.info("OverrideHandler initialized with protected components")
    
    def get_override_reasons(self) -> List[Dict[str, str]]:
        """Return list of valid override reasons for UI selection."""
        return [
            {"value": r.value, "label": r.value.replace("_", " ").title()}
            for r in OverrideReason
        ]
    
    def process_override(
        self, 
        delivery_id: int, 
        original_decision: Dict[str, Any], 
        human_correction: Dict[str, Any], 
        reason: str = None,
        operator_id: str = None
    ) -> Dict[str, Any]:
        """
        Processes a human correction with mandatory reason selection.
        Logs context for future analysis and selective retraining.
        """
        # Validate reason
        if not reason:
            return {
                "status": "error",
                "message": "Override reason is REQUIRED. Please select a reason.",
                "valid_reasons": self.get_override_reasons()
            }
        
        # Parse reason
        try:
            override_reason = OverrideReason(reason)
        except ValueError:
            override_reason = OverrideReason.OTHER
        
        # Build complete context
        override_context = {
            "delivery_id": delivery_id,
            "timestamp": datetime.utcnow().isoformat(),
            "operator_id": operator_id or "unknown",
            "original_decision": original_decision,
            "human_correction": human_correction,
            "reason": override_reason.value,
            "outcome": None  # To be filled after delivery completes
        }
        
        # Determine what can be retrained
        trainable_insights = self._identify_trainable_insights(
            original_decision, human_correction, override_reason
        )
        
        # Log to learning system
        learning_logger.log_decision(delivery_id, {"override": override_context})
        
        # Update stats
        self.reason_stats[override_reason.value] += 1
        self.override_log.append(override_context)
        
        logger.info(
            f"Human override processed for delivery {delivery_id}. "
            f"Reason: {override_reason.value}. Operator: {operator_id}"
        )
        
        return {
            "status": "success",
            "message": "Override recorded. Ethical framework will NOT be modified.",
            "delivery_id": delivery_id,
            "applied_correction": human_correction,
            "trainable_components": trainable_insights["trainable"],
            "protected_components": trainable_insights["protected"],
            "learning_note": trainable_insights["note"]
        }
    
    def _identify_trainable_insights(
        self,
        original: Dict[str, Any],
        correction: Dict[str, Any],
        reason: OverrideReason
    ) -> Dict[str, Any]:
        """
        Identify which components could learn from this override.
        NEVER flags protected components for retraining.
        """
        trainable = []
        protected = list(self.PROTECTED_COMPONENTS)
        note = ""
        
        # Product classification errors -> retrain classifier
        if reason == OverrideReason.INCORRECT_PRODUCT_CLASSIFICATION:
            trainable.append("product_classifier")
            note = "Product category inference may be adjusted based on this feedback."
        
        # Missing context -> improve urgency estimation
        elif reason == OverrideReason.MISSING_URGENCY_CONTEXT:
            trainable.append("urgency_estimator")
            note = "Urgency estimation parameters may be refined."
        
        # Regional issues -> adjust regional weights
        elif reason in [OverrideReason.SPECIAL_CUSTOMER_SITUATION, OverrideReason.OPERATIONAL_CONSTRAINT]:
            trainable.append("regional_weight_adjuster")
            note = "Regional context weights may be adjusted."
        
        # Ethical disagreement -> logged for review but NOT auto-trained
        elif reason == OverrideReason.ETHICAL_DISAGREEMENT:
            trainable = []  # Nothing auto-trainable
            note = (
                "⚠️ Ethical disagreement logged for MANUAL REVIEW. "
                "Core ethical rules are PROTECTED and will not be auto-modified. "
                "Human ethics committee review required for any changes."
            )
        
        # Safety concern -> immediate attention required
        elif reason == OverrideReason.SAFETY_CONCERN:
            trainable = []
            note = (
                "🚨 SAFETY CONCERN flagged. This override has been escalated for immediate review. "
                "No model changes will be made until safety audit is complete."
            )
        
        else:
            note = "Feedback logged. Will be analyzed for patterns before any model adjustments."
        
        return {
            "trainable": trainable,
            "protected": protected,
            "note": note
        }
    
    def record_outcome(self, delivery_id: int, outcome: Dict[str, Any]) -> bool:
        """
        Record the outcome of an overridden delivery.
        Used to validate whether human override improved results.
        """
        for override in self.override_log:
            if override["delivery_id"] == delivery_id:
                override["outcome"] = {
                    **outcome,
                    "recorded_at": datetime.utcnow().isoformat()
                }
                logger.info(f"Outcome recorded for override on delivery {delivery_id}")
                return True
        return False
    
    def get_override_stats(self) -> Dict[str, Any]:
        """Get statistics on override reasons for analysis."""
        total = len(self.override_log)
        
        return {
            "total_overrides": total,
            "by_reason": self.reason_stats,
            "most_common_reason": max(self.reason_stats, key=self.reason_stats.get) if total > 0 else None,
            "ethical_disagreements": self.reason_stats.get(OverrideReason.ETHICAL_DISAGREEMENT.value, 0),
            "safety_concerns": self.reason_stats.get(OverrideReason.SAFETY_CONCERN.value, 0)
        }
    
    def get_pending_reviews(self) -> List[Dict[str, Any]]:
        """Get overrides that were flagged for manual review."""
        return [
            o for o in self.override_log
            if o["reason"] in [
                OverrideReason.ETHICAL_DISAGREEMENT.value,
                OverrideReason.SAFETY_CONCERN.value
            ]
        ]


# Singleton instance
override_handler = OverrideHandler()
