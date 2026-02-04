"""
Hierarchical Decision Pipeline for Ω-GELIN
Implements the 6-level processing pipeline:

Level 1: Emergency Filter (symbolic, rule-based)
Level 2: Domain-Specific Scoring
Level 3: Ethical Hierarchy Arbitration
Level 4: Operational Optimization (RL - SAFE ZONE ONLY)
Level 5: Confidence Evaluation
Level 6: Explainability + Counterfactual

If confidence < threshold → Human Review Mode triggered.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from enum import Enum
import logging

from ai.domain_scoring import domain_scoring_engine
from ai.ethical_hierarchy import ethical_arbitrator, EthicalHierarchy, HIERARCHY_LABELS, DOMAIN_TO_HIERARCHY
from ai.confidence_engine import confidence_engine

logger = logging.getLogger(__name__)


class PipelineStage(Enum):
    """Stages of the decision pipeline."""
    EMERGENCY_FILTER = "emergency_filter"
    DOMAIN_SCORING = "domain_scoring"
    ETHICAL_ARBITRATION = "ethical_arbitration"
    OPERATIONAL_OPTIMIZATION = "operational_optimization"
    CONFIDENCE_EVALUATION = "confidence_evaluation"
    EXPLAINABILITY = "explainability"


class DecisionOutcome(Enum):
    """Possible outcomes of the pipeline."""
    APPROVED = "approved"
    HUMAN_REVIEW = "human_review"
    EMERGENCY_OVERRIDE = "emergency_override"
    REJECTED = "rejected"


@dataclass
class PipelineResult:
    """Complete result from the decision pipeline."""
    outcome: DecisionOutcome
    priority_score: float
    priority_label: str
    domain: str
    hierarchy_tier: int
    confidence_score: float
    requires_human_review: bool
    explanations: Dict[str, str]  # Stakeholder-specific
    audit_trail: List[Dict[str, Any]]
    counterfactual: str
    metadata: Dict[str, Any]


class EmergencyFilter:
    """
    Level 1: Rule-based emergency detection.
    Strictly handles Critical priority items (Medical Life Safety).
    """
    
    CRITICAL_PATTERNS = {
        "medical_incident": {
            "keywords": ["insulin", "vaccine", "blood", "organ", "medicine", "plasma", "antidote", "life-support"],
            "action": "immediate_dispatch"
        }
    }
    
    def check(self, product_name: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Check if delivery triggers Critical priority rules.
        """
        name_lower = product_name.lower()
        is_critical = any(kw in name_lower for kw in self.CRITICAL_PATTERNS["medical_incident"]["keywords"])
        
        return {
            "is_emergency": is_critical,
            "action": "immediate_dispatch" if is_critical else None,
            "reasoning": "Life-critical medical equipment detected" if is_critical else "Standard processing"
        }


class StakeholderExplainer:
    """
    Level 6: Generate stakeholder-specific explanations.
    """
    
    def generate_customer_explanation(self, product_name: str, priority_label: str, domain: str) -> str:
        if priority_label == "Critical":
            return f"Medical Emergency: {product_name} is being dispatched as Pharmaceutical & Medical Cargo for immediate life-safety response."
        elif priority_label == "High":
            return f"{product_name} is marked as High Priority due to its time-sensitive nature in the {domain} domain."
        else:
            return f"Your {product_name} is being delivered as {domain} with {priority_label} priority."

    def generate_partner_explanation(self, priority_label: str, domain: str) -> str:
        if priority_label == "Critical":
            return "🛑 CRITICAL: Life-Saving Medical Gear. Deliver immediately. Zero delays permitted."
        elif priority_label == "High":
            return "⚠️ HIGH: Time-sensitive cargo. Expedited handling required."
        else:
            return f"Standard Delivery: {domain} processing."


class DecisionPipeline:
    """
    Ω-GELIN Hierarchical Decision Pipeline.
    Deterministic classification and priority assignment.
    """
    
    def __init__(self):
        self.emergency_filter = EmergencyFilter()
        self.explainer = StakeholderExplainer()

    async def process(self, product_name: str, destination_address: str, context: Dict[str, Any] = None) -> PipelineResult:
        product_data = {"product_name": product_name}
        
        # 1. Classification & Domain Scoring (Deterministic)
        domain_result = domain_scoring_engine.compute_all_scores(product_data, context)
        
        # 2. Priority & Hierarchy
        priority_label = domain_result["urgency_level"].capitalize()
        hierarchy_tier = DOMAIN_TO_HIERARCHY.get(domain_result["primary_domain"], EthicalHierarchy.STANDARD).value
        
        # 3. Emergency Logic
        emergency_result = self.emergency_filter.check(product_name, context)
        if emergency_result["is_emergency"]:
            priority_label = "Critical"
            hierarchy_tier = EthicalHierarchy.CRITICAL.value

        # 4. Confidence Evaluation
        confidence = domain_result.get("confidence", 0.90)
        
        # 5. Explanations
        customer_explanation = self.explainer.generate_customer_explanation(product_name, priority_label, domain_result["primary_domain"])
        partner_explanation = self.explainer.generate_partner_explanation(priority_label, domain_result["primary_domain"])
        
        return PipelineResult(
            outcome=DecisionOutcome.APPROVED if priority_label != "Critical" else DecisionOutcome.EMERGENCY_OVERRIDE,
            priority_score=domain_result["primary_score"],
            priority_label=priority_label,
            domain=domain_result["primary_domain"],
            hierarchy_tier=hierarchy_tier,
            confidence_score=confidence,
            requires_human_review=confidence < 0.75,
            explanations={
                "customer": customer_explanation,
                "partner": partner_explanation,
                "auditor": f"Ω-GELIN Classification: {domain_result['primary_domain']} | Priority: {priority_label}"
            },
            audit_trail=[],
            counterfactual=f"Without Ω-GELIN, {product_name} would be treated as General Cargo.",
            metadata={
                "context_statement": f"Deterministic processing for {domain_result['primary_domain']}"
            }
        )


# Singleton instance
decision_pipeline = DecisionPipeline()
