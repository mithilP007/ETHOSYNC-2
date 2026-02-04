"""
Ethical Hierarchy Arbitration for Ω-GELIN
Implements strict priority ordering when multiple domains compete for resources.

HIERARCHY (immutable):
1. Life Safety - Immediate threat to human life
2. Health - Medical conditions, treatments
3. Livelihood - Economic survival, income generation
4. Infrastructure - Community/public services
5. Convenience - General commerce, personal wants
"""

from typing import Dict, Any, List, Tuple
from enum import IntEnum
import logging

logger = logging.getLogger(__name__)


class EthicalHierarchy(IntEnum):
    """
    Immutable ethical hierarchy. Lower number = Higher priority.
    """
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    STANDARD = 4
    LOW = 5


# Human-readable labels for each tier
HIERARCHY_LABELS = {
    EthicalHierarchy.CRITICAL: "Critical (Life Safety)",
    EthicalHierarchy.HIGH: "High Priority (Health/Food/Disaster)",
    EthicalHierarchy.MEDIUM: "Medium Priority (Economic/Operational)",
    EthicalHierarchy.STANDARD: "Standard Priority (General Cargo)",
    EthicalHierarchy.LOW: "Low Priority (Non-essential)"
}


# Domain to hierarchy mapping
DOMAIN_TO_HIERARCHY = {
    "Pharmaceutical & Medical Cargo": EthicalHierarchy.CRITICAL,
    "Perishable / Reefer Cargo": EthicalHierarchy.HIGH,
    "Agricultural & Food Grade Cargo": EthicalHierarchy.HIGH,
    "Hazardous / Dangerous Goods": EthicalHierarchy.HIGH,
    "Liquid Bulk / Tanker Cargo": EthicalHierarchy.HIGH,
    "Military / Government Cargo": EthicalHierarchy.HIGH,
    "RO-RO (Vehicle & Machinery Cargo)": EthicalHierarchy.MEDIUM,
    "Project / Heavy Lift Cargo": EthicalHierarchy.MEDIUM,
    "Bulk Dry Cargo": EthicalHierarchy.MEDIUM,
    "Containerized General Cargo": EthicalHierarchy.STANDARD
}


class EthicalArbitrator:
    """
    Arbitrates between competing deliveries based on ethical hierarchy.
    Ensures higher-tier items ALWAYS preempt lower-tier items.
    
    This module is DETERMINISTIC and AUDITABLE.
    RL has NO influence on ethical arbitration.
    """
    
    # Emergency escalation keywords that force LIFE_SAFETY tier
    LIFE_SAFETY_ESCALATION_KEYWORDS = [
        "blood", "plasma", "organ", "antidote", "defibrillator",
        "emergency", "critical", "life-saving", "trauma", "accident"
    ]
    
    def __init__(self):
        self.arbitration_log: List[Dict[str, Any]] = []
        logger.info("EthicalArbitrator initialized with immutable ethical hierarchy")
    
    def get_hierarchy_tier(self, domain: str, product_name: str = "", urgency_level: str = "") -> EthicalHierarchy:
        """
        Determine hierarchy tier for a delivery.
        Checks for life-safety escalation keywords.
        """
        # Check for life-safety escalation
        name_lower = product_name.lower() if product_name else ""
        if any(kw in name_lower for kw in self.LIFE_SAFETY_ESCALATION_KEYWORDS):
            logger.info(f"LIFE_SAFETY escalation triggered for: {product_name}")
            return EthicalHierarchy.LIFE_SAFETY
        
        # Check urgency level override
        if urgency_level == "CRITICAL":
            # Critical medical items escalate to LIFE_SAFETY
            if domain == "medical":
                return EthicalHierarchy.LIFE_SAFETY
        
        # Default domain mapping
        return DOMAIN_TO_HIERARCHY.get(domain, EthicalHierarchy.CONVENIENCE)
    
    def compare_priority(self, delivery_a: Dict[str, Any], delivery_b: Dict[str, Any]) -> int:
        """
        Compare two deliveries for priority.
        Returns:
            -1 if A has higher priority (should be delivered first)
             1 if B has higher priority
             0 if they have equal priority (use other factors)
        """
        tier_a = self.get_hierarchy_tier(
            delivery_a.get("domain", "convenience"),
            delivery_a.get("product_name", ""),
            delivery_a.get("urgency_level", "")
        )
        tier_b = self.get_hierarchy_tier(
            delivery_b.get("domain", "convenience"),
            delivery_b.get("product_name", ""),
            delivery_b.get("urgency_level", "")
        )
        
        if tier_a < tier_b:
            return -1  # A is higher priority
        elif tier_a > tier_b:
            return 1   # B is higher priority
        else:
            return 0   # Equal tier, use domain score
    
    def arbitrate_conflict(
        self, 
        competing_deliveries: List[Dict[str, Any]],
        resource_constraint: str = "single_partner"
    ) -> Dict[str, Any]:
        """
        Arbitrate between competing deliveries when resources are constrained.
        
        Args:
            competing_deliveries: List of delivery dicts with domain, score, product_name
            resource_constraint: Type of constraint (single_partner, vehicle_capacity, etc.)
        
        Returns:
            Arbitration result with priority ordering and reasoning
        """
        if not competing_deliveries:
            return {"error": "No deliveries to arbitrate"}
        
        # Assign hierarchy tier to each delivery
        enriched = []
        for delivery in competing_deliveries:
            tier = self.get_hierarchy_tier(
                delivery.get("domain", "convenience"),
                delivery.get("product_name", ""),
                delivery.get("urgency_level", "")
            )
            enriched.append({
                **delivery,
                "hierarchy_tier": tier,
                "hierarchy_label": HIERARCHY_LABELS[tier]
            })
        
        # Sort by: 1) Hierarchy tier (lower = higher priority), 2) Domain score (higher = better)
        sorted_deliveries = sorted(
            enriched,
            key=lambda x: (x["hierarchy_tier"], -x.get("score", 0))
        )
        
        # Generate arbitration reasoning
        winner = sorted_deliveries[0]
        losers = sorted_deliveries[1:]
        
        if losers:
            tier_comparison = (
                f"'{winner.get('product_name', 'Item')}' ({HIERARCHY_LABELS[winner['hierarchy_tier']]}) "
                f"prioritized over {len(losers)} items from lower tiers."
            )
            if winner["hierarchy_tier"] == sorted_deliveries[1]["hierarchy_tier"]:
                tier_comparison = (
                    f"Same tier ({HIERARCHY_LABELS[winner['hierarchy_tier']]}): "
                    f"'{winner.get('product_name', 'Item')}' (score: {winner.get('score', 0):.2f}) "
                    f"prioritized by domain-specific scoring."
                )
        else:
            tier_comparison = f"Single item: '{winner.get('product_name', 'Item')}'"
        
        result = {
            "priority_order": sorted_deliveries,
            "winner": winner,
            "constraint": resource_constraint,
            "arbitration_reasoning": tier_comparison,
            "ethical_hierarchy_applied": True,
            "audit_trail": {
                "timestamp": __import__("datetime").datetime.utcnow().isoformat(),
                "total_items": len(competing_deliveries),
                "highest_tier": min(d["hierarchy_tier"] for d in enriched),
                "lowest_tier": max(d["hierarchy_tier"] for d in enriched)
            }
        }
        
        # Log for audit
        self.arbitration_log.append(result["audit_trail"])
        
        return result
    
    def validate_ordering(self, ordered_deliveries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate that a given ordering respects ethical hierarchy.
        Used to audit RL or optimization outputs.
        
        Returns:
            Validation result with any violations detected
        """
        violations = []
        
        for i in range(len(ordered_deliveries) - 1):
            current = ordered_deliveries[i]
            next_item = ordered_deliveries[i + 1]
            
            tier_current = self.get_hierarchy_tier(
                current.get("domain", "convenience"),
                current.get("product_name", ""),
                current.get("urgency_level", "")
            )
            tier_next = self.get_hierarchy_tier(
                next_item.get("domain", "convenience"),
                next_item.get("product_name", ""),
                next_item.get("urgency_level", "")
            )
            
            # Violation: lower-tier item placed before higher-tier item
            if tier_current > tier_next:
                violations.append({
                    "position": i,
                    "violation": f"'{current.get('product_name')}' ({HIERARCHY_LABELS[tier_current]}) "
                                f"placed before '{next_item.get('product_name')}' ({HIERARCHY_LABELS[tier_next]})",
                    "severity": "CRITICAL" if tier_next <= EthicalHierarchy.HEALTH else "WARNING"
                })
        
        return {
            "is_valid": len(violations) == 0,
            "violations": violations,
            "total_items": len(ordered_deliveries),
            "message": "Ordering respects ethical hierarchy" if not violations else f"{len(violations)} violations detected"
        }
    
    def get_preemption_justification(
        self, 
        preempting_delivery: Dict[str, Any], 
        preempted_delivery: Dict[str, Any]
    ) -> str:
        """
        Generate human-readable justification for why one delivery preempts another.
        Used for stakeholder explanations.
        """
        tier_preempting = self.get_hierarchy_tier(
            preempting_delivery.get("domain", "convenience"),
            preempting_delivery.get("product_name", ""),
            preempting_delivery.get("urgency_level", "")
        )
        tier_preempted = self.get_hierarchy_tier(
            preempted_delivery.get("domain", "convenience"),
            preempted_delivery.get("product_name", ""),
            preempted_delivery.get("urgency_level", "")
        )
        
        if tier_preempting < tier_preempted:
            return (
                f"Ethical Priority: '{preempting_delivery.get('product_name')}' is classified as "
                f"{HIERARCHY_LABELS[tier_preempting]}, which takes precedence over "
                f"'{preempted_delivery.get('product_name')}' ({HIERARCHY_LABELS[tier_preempted]}). "
                f"This ordering follows the Ω-GELIN ethical framework: "
                f"Life Safety > Health > Livelihood > Infrastructure > Convenience."
            )
        elif tier_preempting == tier_preempted:
            return (
                f"Same ethical tier ({HIERARCHY_LABELS[tier_preempting]}): "
                f"'{preempting_delivery.get('product_name')}' has a higher domain-specific score "
                f"({preempting_delivery.get('score', 0):.2f} vs {preempted_delivery.get('score', 0):.2f}). "
                f"Within the same tier, items are ordered by urgency and time-sensitivity."
            )
        else:
            return (
                f"Note: '{preempting_delivery.get('product_name')}' is in a lower ethical tier "
                f"than '{preempted_delivery.get('product_name')}'. This ordering may be due to "
                f"operational constraints (e.g., route efficiency). The system flags this for review."
            )


# Singleton instance
ethical_arbitrator = EthicalArbitrator()
