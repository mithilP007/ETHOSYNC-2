"""
Economic Viability Layer for Ω-GELIN
Implements Ethical ROI Calculator to demonstrate business value of ethical decisions.

Ethical_ROI = (Trust Gain + Brand Value + Regulatory Safety)
            - (Delivery Delay Cost + Operational Overhead)

Displayed in admin dashboard to justify ethical logistics investment.
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


@dataclass
class EthicalROI:
    """Ethical Return on Investment calculation result."""
    ethical_roi_score: float
    trust_gain_value: float
    brand_value_impact: float
    regulatory_safety_value: float
    delay_cost: float
    operational_overhead: float
    net_ethical_value: float
    period: str
    breakdown: Dict[str, Any]


class EconomicCalculator:
    """
    Calculates the economic viability of ethical logistics decisions.
    Quantifies intangible benefits to justify ethical overhead.
    """
    
    # Economic value weights (configurable per organization)
    # Values are in arbitrary "value units" that can be calibrated to currency
    
    # Trust & Brand
    TRUST_VALUE_PER_CRITICAL_ONTIME = 50  # Customer trust increase
    TRUST_VALUE_PER_AVOIDED_COMPLAINT = 100  # Avoided negative review
    BRAND_VALUE_MULTIPLIER = 1.5  # Long-term brand equity factor
    
    # Regulatory
    REGULATORY_COMPLIANCE_VALUE = 200  # Per audit period
    PENALTY_AVOIDED_PER_VIOLATION = 500  # Potential regulatory penalty
    
    # Costs
    DELAY_COST_PER_MINUTE = 0.5  # Operational cost of delay
    ETHICAL_OVERHEAD_PER_DECISION = 0.1  # Additional compute/time
    HUMAN_REVIEW_COST = 5  # Cost of human oversight
    
    def __init__(self):
        self._decision_log: List[Dict[str, Any]] = []
        logger.info("EconomicCalculator initialized")
    
    def log_decision(self, decision_data: Dict[str, Any]):
        """Log a decision for economic analysis."""
        self._decision_log.append({
            **decision_data,
            "timestamp": datetime.utcnow()
        })
    
    def calculate_trust_gain(self, decisions: List[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Calculate trust value gained from ethical prioritization.
        """
        decisions = decisions or self._decision_log
        
        critical_on_time = sum(
            1 for d in decisions
            if d.get("priority_label") == "Critical" and d.get("delivered_on_time", True)
        )
        
        complaints_avoided = sum(
            1 for d in decisions
            if d.get("ethical_handling", True) and not d.get("complaint_received", False)
        )
        
        base_trust = critical_on_time * self.TRUST_VALUE_PER_CRITICAL_ONTIME
        complaint_value = complaints_avoided * self.TRUST_VALUE_PER_AVOIDED_COMPLAINT
        
        total_trust = base_trust + complaint_value
        
        return {
            "trust_value": total_trust,
            "critical_on_time_count": critical_on_time,
            "complaints_avoided": complaints_avoided,
            "base_trust_value": base_trust,
            "complaint_value": complaint_value
        }
    
    def calculate_brand_value(self, trust_value: float) -> Dict[str, float]:
        """
        Calculate long-term brand value from trust accumulation.
        Brand value compounds over time.
        """
        brand_equity = trust_value * self.BRAND_VALUE_MULTIPLIER
        
        # Additional value from ethical positioning
        ethical_premium = len(self._decision_log) * 0.5  # Small premium per ethical decision
        
        return {
            "brand_equity": brand_equity,
            "ethical_premium": ethical_premium,
            "total_brand_value": brand_equity + ethical_premium
        }
    
    def calculate_regulatory_safety(self, decisions: List[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Calculate value from regulatory compliance and risk avoidance.
        """
        decisions = decisions or self._decision_log
        
        # Compliance value
        base_compliance = self.REGULATORY_COMPLIANCE_VALUE
        
        # Violations avoided (times when ethical rules prevented bad decisions)
        violations_avoided = sum(
            1 for d in decisions
            if d.get("emergency_handled", False) or d.get("ethical_override_applied", False)
        )
        
        penalty_value = violations_avoided * self.PENALTY_AVOIDED_PER_VIOLATION
        
        return {
            "base_compliance_value": base_compliance,
            "violations_avoided": violations_avoided,
            "penalty_value_avoided": penalty_value,
            "total_regulatory_value": base_compliance + penalty_value
        }
    
    def calculate_delay_cost(self, decisions: List[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Calculate cost of ethical delays (when we delay lower priority for higher).
        """
        decisions = decisions or self._decision_log
        
        total_delay_minutes = sum(
            d.get("ethical_delay_minutes", 0) for d in decisions
        )
        
        delay_cost = total_delay_minutes * self.DELAY_COST_PER_MINUTE
        
        return {
            "total_delay_minutes": total_delay_minutes,
            "cost_per_minute": self.DELAY_COST_PER_MINUTE,
            "total_delay_cost": delay_cost
        }
    
    def calculate_operational_overhead(self, decisions: List[Dict[str, Any]] = None) -> Dict[str, float]:
        """
        Calculate operational overhead of running ethical AI.
        """
        decisions = decisions or self._decision_log
        
        decision_count = len(decisions)
        human_reviews = sum(1 for d in decisions if d.get("human_review_required", False))
        
        ai_overhead = decision_count * self.ETHICAL_OVERHEAD_PER_DECISION
        review_cost = human_reviews * self.HUMAN_REVIEW_COST
        
        return {
            "total_decisions": decision_count,
            "human_reviews": human_reviews,
            "ai_overhead_cost": ai_overhead,
            "human_review_cost": review_cost,
            "total_overhead": ai_overhead + review_cost
        }
    
    def calculate_ethical_roi(self, period: str = "last_7d") -> EthicalROI:
        """
        Calculate comprehensive Ethical ROI.
        """
        trust = self.calculate_trust_gain()
        brand = self.calculate_brand_value(trust["trust_value"])
        regulatory = self.calculate_regulatory_safety()
        delay = self.calculate_delay_cost()
        overhead = self.calculate_operational_overhead()
        
        # Benefits
        total_benefits = trust["trust_value"] + brand["total_brand_value"] + regulatory["total_regulatory_value"]
        
        # Costs
        total_costs = delay["total_delay_cost"] + overhead["total_overhead"]
        
        # Net value
        net_value = total_benefits - total_costs
        
        # ROI as percentage (if costs > 0)
        if total_costs > 0:
            roi_score = (net_value / total_costs) * 100
        else:
            roi_score = 100.0 if net_value > 0 else 0.0
        
        return EthicalROI(
            ethical_roi_score=round(roi_score, 1),
            trust_gain_value=trust["trust_value"],
            brand_value_impact=brand["total_brand_value"],
            regulatory_safety_value=regulatory["total_regulatory_value"],
            delay_cost=delay["total_delay_cost"],
            operational_overhead=overhead["total_overhead"],
            net_ethical_value=net_value,
            period=period,
            breakdown={
                "trust": trust,
                "brand": brand,
                "regulatory": regulatory,
                "delay": delay,
                "overhead": overhead
            }
        )
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """
        Get summary for admin dashboard display.
        """
        roi = self.calculate_ethical_roi()
        
        return {
            "roi_score": f"{roi.ethical_roi_score:.0f}%",
            "net_value": roi.net_ethical_value,
            "trust_gain": roi.trust_gain_value,
            "brand_impact": roi.brand_value_impact,
            "regulatory_compliance": roi.regulatory_safety_value,
            "costs": {
                "delay": roi.delay_cost,
                "overhead": roi.operational_overhead
            },
            "verdict": self._get_roi_verdict(roi.ethical_roi_score),
            "total_decisions_analyzed": len(self._decision_log)
        }
    
    def _get_roi_verdict(self, roi_score: float) -> str:
        """Get human-readable verdict based on ROI score."""
        if roi_score >= 200:
            return "EXCELLENT - Ethical logistics is highly profitable"
        elif roi_score >= 100:
            return "STRONG - Clear positive return on ethical investment"
        elif roi_score >= 50:
            return "GOOD - Moderate return with significant risk reduction"
        elif roi_score >= 0:
            return "NEUTRAL - Ethical costs balanced by benefits"
        else:
            return "REVIEW NEEDED - Consider optimizing ethical overhead"
    
    def clear_logs(self):
        """Clear decision logs."""
        self._decision_log.clear()
        logger.info("Economic calculator logs cleared")


# Singleton instance
economic_calculator = EconomicCalculator()
