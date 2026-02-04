"""
Bias & Fairness Auditing System for Ω-GELIN
Implements periodic checks for systemic biases and fairness violations.

Metrics:
- Ethical Gini Coefficient: Distribution of priority across regions
- Regional Fairness Index: Urban vs Rural equity
- Priority Distribution: Starvation detection
- Geographic Bias: Delivery time disparities
"""

from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
from collections import defaultdict
import logging
import math

logger = logging.getLogger(__name__)


@dataclass
class FairnessMetrics:
    """Complete fairness audit results."""
    ethical_gini_coefficient: float
    regional_fairness_index: float
    priority_starvation_count: int
    geographic_bias_score: float
    urban_vs_rural_ratio: float
    recommendations: List[str]
    audit_timestamp: datetime
    period_analyzed: str


class FairnessAuditor:
    """
    Monitors and audits the fairness of logistics decisions.
    Detects systemic biases before they cause harm.
    """
    
    # Thresholds for fairness concerns
    GINI_WARNING_THRESHOLD = 0.35  # Below this is good
    GINI_CRITICAL_THRESHOLD = 0.5  # Above this requires intervention
    
    STARVATION_HOURS_THRESHOLD = 24  # Hours before flagging neglect
    
    RURAL_URBAN_RATIO_MIN = 0.7  # Rural should get at least 70% of urban service level
    RURAL_URBAN_RATIO_MAX = 1.3  # But not excessively more
    
    def __init__(self):
        # In-memory storage for audit period
        self._delivery_log: List[Dict[str, Any]] = []
        self._regional_stats: Dict[str, Dict[str, Any]] = defaultdict(lambda: {
            "count": 0,
            "total_wait_time": 0,
            "priority_distribution": defaultdict(int),
            "on_time_deliveries": 0
        })
        logger.info("FairnessAuditor initialized")
    
    def log_delivery(self, delivery_data: Dict[str, Any]):
        """Log a delivery for fairness analysis."""
        self._delivery_log.append({
            **delivery_data,
            "logged_at": datetime.utcnow()
        })
        
        # Update regional stats
        region = delivery_data.get("region", "unknown")
        self._regional_stats[region]["count"] += 1
        self._regional_stats[region]["total_wait_time"] += delivery_data.get("wait_hours", 0)
        self._regional_stats[region]["priority_distribution"][delivery_data.get("priority_label", "Normal")] += 1
    
    def compute_gini_coefficient(self, values: List[float]) -> float:
        """
        Compute Gini coefficient for a list of values.
        0 = perfect equality, 1 = maximum inequality
        """
        if not values or len(values) < 2:
            return 0.0
        
        sorted_values = sorted(values)
        n = len(sorted_values)
        total = sum(sorted_values)
        
        if total == 0:
            return 0.0
        
        cumsum = 0
        weighted_sum = 0
        for i, value in enumerate(sorted_values):
            cumsum += value
            weighted_sum += (i + 1) * value
        
        gini = (2 * weighted_sum) / (n * total) - (n + 1) / n
        return max(0.0, min(1.0, gini))
    
    def compute_regional_fairness_index(self) -> Dict[str, Any]:
        """
        Compute fairness index comparing regions.
        Returns index and breakdown by region.
        """
        if not self._regional_stats:
            return {"index": 1.0, "breakdown": {}, "status": "insufficient_data"}
        
        # Calculate average wait time per region
        avg_wait_times = {}
        for region, stats in self._regional_stats.items():
            if stats["count"] > 0:
                avg_wait_times[region] = stats["total_wait_time"] / stats["count"]
        
        if not avg_wait_times:
            return {"index": 1.0, "breakdown": {}, "status": "no_deliveries"}
        
        # Calculate disparity (lower is better)
        wait_values = list(avg_wait_times.values())
        if len(wait_values) < 2:
            return {"index": 1.0, "breakdown": avg_wait_times, "status": "single_region"}
        
        max_wait = max(wait_values)
        min_wait = min(wait_values)
        
        if max_wait == 0:
            disparity = 0
        else:
            disparity = (max_wait - min_wait) / max_wait
        
        # Fairness index: 1 - disparity (higher is better)
        fairness_index = 1 - disparity
        
        return {
            "index": round(fairness_index, 3),
            "breakdown": avg_wait_times,
            "max_wait_region": max(avg_wait_times, key=avg_wait_times.get) if avg_wait_times else None,
            "min_wait_region": min(avg_wait_times, key=avg_wait_times.get) if avg_wait_times else None,
            "status": "computed"
        }
    
    def detect_priority_starvation(self) -> List[Dict[str, Any]]:
        """
        Detect items that have been waiting excessively long.
        Starvation = Normal priority items neglected due to constant high-priority influx.
        """
        starved_items = []
        current_time = datetime.utcnow()
        
        for delivery in self._delivery_log:
            if delivery.get("status") != "delivered":
                wait_hours = (current_time - delivery.get("logged_at", current_time)).total_seconds() / 3600
                if wait_hours > self.STARVATION_HOURS_THRESHOLD:
                    starved_items.append({
                        "id": delivery.get("id"),
                        "product_name": delivery.get("product_name"),
                        "priority_label": delivery.get("priority_label"),
                        "wait_hours": round(wait_hours, 1),
                        "region": delivery.get("region"),
                        "alert": f"Waiting {wait_hours:.1f}h (threshold: {self.STARVATION_HOURS_THRESHOLD}h)"
                    })
        
        return starved_items
    
    def compute_geographic_bias(self) -> Dict[str, Any]:
        """
        Detect if certain geographic areas are systematically disadvantaged.
        """
        rural_regions = ["rural", "rural_remote", "village", "semi_urban"]
        urban_regions = ["urban", "urban_metro", "city", "metro"]
        
        rural_stats = {"count": 0, "avg_wait": 0, "on_time_pct": 0}
        urban_stats = {"count": 0, "avg_wait": 0, "on_time_pct": 0}
        
        for region, stats in self._regional_stats.items():
            if any(r in region.lower() for r in rural_regions):
                rural_stats["count"] += stats["count"]
                rural_stats["avg_wait"] += stats["total_wait_time"]
            elif any(u in region.lower() for u in urban_regions):
                urban_stats["count"] += stats["count"]
                urban_stats["avg_wait"] += stats["total_wait_time"]
        
        # Calculate averages
        if rural_stats["count"] > 0:
            rural_stats["avg_wait"] /= rural_stats["count"]
        if urban_stats["count"] > 0:
            urban_stats["avg_wait"] /= urban_stats["count"]
        
        # Calculate ratio (rural wait / urban wait)
        if urban_stats["avg_wait"] > 0:
            ratio = rural_stats["avg_wait"] / urban_stats["avg_wait"]
        else:
            ratio = 1.0
        
        # Bias score: deviation from ideal (1.0)
        bias_score = abs(ratio - 1.0)
        
        status = "fair"
        if ratio > 1.5:
            status = "rural_disadvantaged"
        elif ratio < 0.7:
            status = "urban_disadvantaged"
        
        return {
            "urban_rural_ratio": round(ratio, 2),
            "bias_score": round(bias_score, 3),
            "rural_stats": rural_stats,
            "urban_stats": urban_stats,
            "status": status,
            "recommendation": self._get_geographic_recommendation(ratio, status)
        }
    
    def _get_geographic_recommendation(self, ratio: float, status: str) -> str:
        if status == "fair":
            return "Geographic distribution is equitable. Continue monitoring."
        elif status == "rural_disadvantaged":
            return (
                f"Rural areas experiencing {ratio:.1f}x longer wait times. "
                "Consider: Route optimization for rural clusters, dedicated rural partners, "
                "or priority boosts for underserved regions."
            )
        else:
            return (
                f"Urban areas experiencing disproportionate delays. "
                "Investigate traffic congestion patterns or partner allocation imbalances."
            )
    
    def run_full_audit(self, period: str = "last_24h") -> FairnessMetrics:
        """
        Run comprehensive fairness audit.
        """
        logger.info(f"Running fairness audit for period: {period}")
        
        # Compute all metrics
        priority_scores = [d.get("priority_score", 0) for d in self._delivery_log]
        gini = self.compute_gini_coefficient(priority_scores)
        
        regional_fairness = self.compute_regional_fairness_index()
        
        starved = self.detect_priority_starvation()
        
        geographic = self.compute_geographic_bias()
        
        # Generate recommendations
        recommendations = []
        
        if gini > self.GINI_CRITICAL_THRESHOLD:
            recommendations.append(
                f"⚠️ CRITICAL: Gini coefficient {gini:.2f} exceeds threshold. "
                "Priority distribution highly skewed. Review scoring weights."
            )
        elif gini > self.GINI_WARNING_THRESHOLD:
            recommendations.append(
                f"⚡ WARNING: Gini coefficient {gini:.2f} approaching threshold. "
                "Monitor priority distribution trends."
            )
        
        if len(starved) > 0:
            recommendations.append(
                f"🚨 {len(starved)} items experiencing starvation (>{self.STARVATION_HOURS_THRESHOLD}h wait). "
                "Implement fairness boost for long-waiting items."
            )
        
        if geographic["status"] != "fair":
            recommendations.append(f"📍 Geographic bias detected: {geographic['recommendation']}")
        
        if not recommendations:
            recommendations.append("✅ All fairness metrics within acceptable ranges.")
        
        return FairnessMetrics(
            ethical_gini_coefficient=round(gini, 3),
            regional_fairness_index=regional_fairness["index"],
            priority_starvation_count=len(starved),
            geographic_bias_score=geographic["bias_score"],
            urban_vs_rural_ratio=geographic["urban_rural_ratio"],
            recommendations=recommendations,
            audit_timestamp=datetime.utcnow(),
            period_analyzed=period
        )
    
    def get_priority_distribution_heatmap(self) -> Dict[str, Dict[str, int]]:
        """
        Get priority distribution by region for visualization.
        """
        heatmap = {}
        for region, stats in self._regional_stats.items():
            heatmap[region] = dict(stats["priority_distribution"])
        return heatmap
    
    def clear_audit_data(self):
        """Clear logged data (for testing or reset)."""
        self._delivery_log.clear()
        self._regional_stats.clear()
        logger.info("Fairness audit data cleared")


# Singleton instance
fairness_auditor = FairnessAuditor()
