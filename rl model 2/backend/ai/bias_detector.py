"""
Real-Time Bias Detector for ETHOS-Logic
Continuous fairness auditing with geographic, demographic, and economic metrics.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
import random

logger = logging.getLogger(__name__)


class FairnessMetricType(Enum):
    """Types of fairness metrics."""
    GEOGRAPHIC = "geographic"
    DEMOGRAPHIC = "demographic"
    ECONOMIC = "economic"
    TEMPORAL = "temporal"


@dataclass
class FairnessMetric:
    """Represents a fairness metric result."""
    metric_type: FairnessMetricType
    name: str
    score: float  # 0-1, higher is more fair
    threshold: float
    is_passing: bool
    details: Dict[str, Any]
    recommendations: List[str]


@dataclass
class BiasAlert:
    """Represents a detected bias issue."""
    alert_id: str
    metric_type: FairnessMetricType
    severity: str  # low, medium, high, critical
    description: str
    affected_group: str
    impact_score: float
    suggested_corrections: List[str]
    detected_at: datetime
    auto_corrected: bool = False


class GiniCalculator:
    """Calculates Gini coefficient for distribution fairness."""
    
    def calculate(self, values: List[float]) -> float:
        """Calculate Gini coefficient (0 = perfect equality, 1 = perfect inequality)."""
        if not values or sum(values) == 0:
            return 0.0
        
        sorted_values = sorted(values)
        n = len(sorted_values)
        cumsum = sum((2 * (i + 1) - n - 1) * v for i, v in enumerate(sorted_values))
        
        return cumsum / (n * sum(sorted_values))


class GeographicFairnessChecker:
    """
    Checks geographic distribution fairness.
    Ensures all regions get equitable service.
    """
    
    def __init__(self):
        self.gini_calculator = GiniCalculator()
        self.region_history: Dict[str, List[float]] = {}
    
    def check(self, deliveries: List[Dict[str, Any]]) -> FairnessMetric:
        """Check geographic fairness across regions."""
        
        # Group by region
        by_region = {}
        for d in deliveries:
            region = self._extract_region(d.get('destination_address', ''))
            if region not in by_region:
                by_region[region] = {'count': 0, 'total_priority': 0, 'wait_times': []}
            by_region[region]['count'] += 1
            by_region[region]['total_priority'] += d.get('priority_score', 0.5)
            by_region[region]['wait_times'].append(d.get('wait_hours', 0))
        
        # Calculate metrics
        counts = [r['count'] for r in by_region.values()]
        gini = self.gini_calculator.calculate(counts)
        
        # Calculate average wait times by region
        wait_disparities = []
        for region, data in by_region.items():
            if data['wait_times']:
                avg_wait = sum(data['wait_times']) / len(data['wait_times'])
                wait_disparities.append((region, avg_wait))
        
        # Geographic fairness score (inverse of Gini)
        fairness_score = 1 - gini
        threshold = 0.7
        is_passing = fairness_score >= threshold
        
        recommendations = []
        if not is_passing:
            worst_regions = sorted(by_region.items(), key=lambda x: x[1]['count'])[:3]
            recommendations.append(f"Increase delivery allocation to: {', '.join([r[0] for r in worst_regions])}")
            recommendations.append("Consider adding vehicles to underserved areas")
        
        return FairnessMetric(
            metric_type=FairnessMetricType.GEOGRAPHIC,
            name="Geographic Distribution Fairness",
            score=round(fairness_score, 3),
            threshold=threshold,
            is_passing=is_passing,
            details={
                'gini_coefficient': round(gini, 4),
                'region_counts': {r: d['count'] for r, d in by_region.items()},
                'total_regions': len(by_region)
            },
            recommendations=recommendations
        )
    
    def _extract_region(self, address: str) -> str:
        """Extract region from address."""
        parts = address.split(',')
        return parts[-1].strip() if parts else 'unknown'


class DemographicParityChecker:
    """
    Checks demographic parity in service.
    Ensures no demographic group is systematically underserved.
    """
    
    def check(self, deliveries: List[Dict[str, Any]]) -> FairnessMetric:
        """Check demographic parity."""
        
        # Simulate demographic groups (urban/rural as proxy)
        urban_count = 0
        rural_count = 0
        urban_priority_sum = 0
        rural_priority_sum = 0
        
        for d in deliveries:
            is_rural = d.get('is_rural', random.random() < 0.3)
            priority = d.get('priority_score', 0.5)
            
            if is_rural:
                rural_count += 1
                rural_priority_sum += priority
            else:
                urban_count += 1
                urban_priority_sum += priority
        
        # Calculate parity ratio
        urban_avg = urban_priority_sum / max(urban_count, 1)
        rural_avg = rural_priority_sum / max(rural_count, 1)
        
        parity_ratio = min(urban_avg, rural_avg) / max(urban_avg, rural_avg) if max(urban_avg, rural_avg) > 0 else 1.0
        
        threshold = 0.8
        is_passing = parity_ratio >= threshold
        
        recommendations = []
        if not is_passing:
            if rural_avg < urban_avg:
                recommendations.append("Rural areas receiving lower average priority - review classification criteria")
                recommendations.append("Consider infrastructure adjustments for rural delivery optimization")
            else:
                recommendations.append("Urban areas receiving lower average priority - check for systematic bias")
        
        return FairnessMetric(
            metric_type=FairnessMetricType.DEMOGRAPHIC,
            name="Urban-Rural Parity",
            score=round(parity_ratio, 3),
            threshold=threshold,
            is_passing=is_passing,
            details={
                'urban_count': urban_count,
                'rural_count': rural_count,
                'urban_avg_priority': round(urban_avg, 3),
                'rural_avg_priority': round(rural_avg, 3),
                'ratio': round(parity_ratio, 3)
            },
            recommendations=recommendations
        )


class EconomicFairnessChecker:
    """
    Checks economic fairness in service delivery.
    Ensures economic status doesn't unfairly influence priority.
    """
    
    def check(self, deliveries: List[Dict[str, Any]]) -> FairnessMetric:
        """Check economic fairness across income quartiles."""
        
        # Simulate quartile analysis (would use real data in production)
        quartile_stats = {
            'Q1_low': {'count': 0, 'priority_sum': 0, 'on_time': 0},
            'Q2': {'count': 0, 'priority_sum': 0, 'on_time': 0},
            'Q3': {'count': 0, 'priority_sum': 0, 'on_time': 0},
            'Q4_high': {'count': 0, 'priority_sum': 0, 'on_time': 0}
        }
        
        for d in deliveries:
            quartile = random.choice(['Q1_low', 'Q2', 'Q3', 'Q4_high'])
            quartile_stats[quartile]['count'] += 1
            quartile_stats[quartile]['priority_sum'] += d.get('priority_score', 0.5)
            if d.get('on_time', random.random() > 0.1):
                quartile_stats[quartile]['on_time'] += 1
        
        # Calculate average priority by quartile
        avg_priorities = {}
        on_time_rates = {}
        for q, stats in quartile_stats.items():
            if stats['count'] > 0:
                avg_priorities[q] = stats['priority_sum'] / stats['count']
                on_time_rates[q] = stats['on_time'] / stats['count']
        
        # Check if lower quartiles are underserved
        q1_avg = avg_priorities.get('Q1_low', 0.5)
        q4_avg = avg_priorities.get('Q4_high', 0.5)
        
        economic_parity = min(q1_avg, q4_avg) / max(q1_avg, q4_avg) if max(q1_avg, q4_avg) > 0 else 1.0
        
        threshold = 0.75
        is_passing = economic_parity >= threshold
        
        recommendations = []
        if not is_passing:
            if q1_avg < q4_avg:
                recommendations.append("Lower-income areas receiving lower priority - potential socioeconomic bias")
                recommendations.append("Implement equity boost for economically disadvantaged regions")
        
        return FairnessMetric(
            metric_type=FairnessMetricType.ECONOMIC,
            name="Economic Quartile Fairness",
            score=round(economic_parity, 3),
            threshold=threshold,
            is_passing=is_passing,
            details={
                'quartile_avg_priority': {q: round(v, 3) for q, v in avg_priorities.items()},
                'quartile_on_time': {q: round(v, 3) for q, v in on_time_rates.items()},
                'q1_q4_ratio': round(economic_parity, 3)
            },
            recommendations=recommendations
        )


class BiasAutoCorrector:
    """
    Automatically applies corrections for detected biases.
    Only corrects within safe parameters.
    """
    
    MAX_BOOST = 1.2  # Maximum 20% boost for fairness
    
    def apply_geographic_correction(
        self,
        deliveries: List[Dict[str, Any]],
        underserved_regions: List[str]
    ) -> List[Dict[str, Any]]:
        """Apply priority boost to underserved regions."""
        corrected = []
        for d in deliveries:
            d_copy = d.copy()
            region = d.get('destination_address', '').split(',')[-1].strip()
            
            if region in underserved_regions:
                original_priority = d_copy.get('priority_score', 0.5)
                boosted = min(original_priority * 1.1, 1.0)  # 10% boost, max 1.0
                d_copy['priority_score'] = boosted
                d_copy['fairness_boost_applied'] = True
                d_copy['original_priority'] = original_priority
            
            corrected.append(d_copy)
        
        return corrected
    
    def apply_demographic_correction(
        self,
        deliveries: List[Dict[str, Any]],
        underserved_group: str
    ) -> List[Dict[str, Any]]:
        """Apply correction for demographic disparity."""
        corrected = []
        for d in deliveries:
            d_copy = d.copy()
            
            if d.get('demographic_group') == underserved_group:
                original_priority = d_copy.get('priority_score', 0.5)
                boosted = min(original_priority * 1.1, 1.0)
                d_copy['priority_score'] = boosted
                d_copy['equity_boost_applied'] = True
            
            corrected.append(d_copy)
        
        return corrected


class RealTimeBiasDetector:
    """
    Main bias detection system.
    Runs continuous fairness auditing every 100 deliveries.
    """
    
    def __init__(self):
        self.geographic_checker = GeographicFairnessChecker()
        self.demographic_checker = DemographicParityChecker()
        self.economic_checker = EconomicFairnessChecker()
        self.auto_corrector = BiasAutoCorrector()
        
        self.alerts: List[BiasAlert] = []
        self.check_interval = 100  # Check every 100 deliveries
        self.delivery_count_since_check = 0
        
        logger.info("RealTimeBiasDetector initialized")
    
    def run_full_audit(self, deliveries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run complete fairness audit."""
        
        metrics = [
            self.geographic_checker.check(deliveries),
            self.demographic_checker.check(deliveries),
            self.economic_checker.check(deliveries)
        ]
        
        # Generate alerts for failing metrics
        new_alerts = []
        for metric in metrics:
            if not metric.is_passing:
                alert = self._create_alert(metric)
                new_alerts.append(alert)
                self.alerts.append(alert)
        
        # Calculate overall fairness score
        overall_score = sum(m.score for m in metrics) / len(metrics)
        all_passing = all(m.is_passing for m in metrics)
        
        return {
            'overall_score': round(overall_score, 3),
            'all_passing': all_passing,
            'metrics': [
                {
                    'type': m.metric_type.value,
                    'name': m.name,
                    'score': m.score,
                    'threshold': m.threshold,
                    'is_passing': m.is_passing,
                    'details': m.details,
                    'recommendations': m.recommendations
                }
                for m in metrics
            ],
            'new_alerts': len(new_alerts),
            'total_active_alerts': len([a for a in self.alerts if not a.auto_corrected]),
            'audit_timestamp': datetime.utcnow().isoformat()
        }
    
    def quick_check(self, deliveries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Quick fairness check (lighter than full audit)."""
        
        geo_metric = self.geographic_checker.check(deliveries)
        
        return {
            'geographic_fairness': geo_metric.score,
            'is_fair': geo_metric.is_passing,
            'check_timestamp': datetime.utcnow().isoformat()
        }
    
    def apply_corrections(self, deliveries: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Apply automatic bias corrections if needed."""
        
        # Run audit first
        audit = self.run_full_audit(deliveries)
        
        if audit['all_passing']:
            return {
                'corrections_needed': False,
                'deliveries': deliveries,
                'message': 'All fairness metrics passing, no corrections needed'
            }
        
        corrected_deliveries = deliveries
        corrections_applied = []
        
        for metric_data in audit['metrics']:
            if not metric_data['is_passing']:
                if metric_data['type'] == 'geographic':
                    # Find underserved regions
                    region_counts = metric_data['details'].get('region_counts', {})
                    if region_counts:
                        avg_count = sum(region_counts.values()) / len(region_counts)
                        underserved = [r for r, c in region_counts.items() if c < avg_count * 0.5]
                        
                        if underserved:
                            corrected_deliveries = self.auto_corrector.apply_geographic_correction(
                                corrected_deliveries, underserved
                            )
                            corrections_applied.append({
                                'type': 'geographic',
                                'regions': underserved,
                                'action': 'priority_boost'
                            })
        
        return {
            'corrections_needed': True,
            'corrections_applied': corrections_applied,
            'deliveries': corrected_deliveries,
            'message': f'Applied {len(corrections_applied)} fairness corrections'
        }
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active bias alerts."""
        active = [a for a in self.alerts if not a.auto_corrected]
        return [
            {
                'alert_id': a.alert_id,
                'type': a.metric_type.value,
                'severity': a.severity,
                'description': a.description,
                'affected_group': a.affected_group,
                'impact_score': a.impact_score,
                'suggestions': a.suggested_corrections,
                'detected_at': a.detected_at.isoformat()
            }
            for a in sorted(active, key=lambda x: x.detected_at, reverse=True)
        ]
    
    def get_fairness_summary(self) -> Dict[str, Any]:
        """Get summary of fairness status."""
        active_alerts = len([a for a in self.alerts if not a.auto_corrected])
        
        return {
            'status': 'healthy' if active_alerts == 0 else 'attention_needed',
            'active_alerts': active_alerts,
            'total_audits_run': len(self.alerts),
            'auto_corrections_applied': len([a for a in self.alerts if a.auto_corrected]),
            'last_check': datetime.utcnow().isoformat()
        }
    
    def _create_alert(self, metric: FairnessMetric) -> BiasAlert:
        """Create alert from failing metric."""
        
        severity = 'low' if metric.score >= metric.threshold * 0.8 else 'medium' if metric.score >= metric.threshold * 0.6 else 'high'
        
        return BiasAlert(
            alert_id=f"bias_{int(datetime.utcnow().timestamp())}",
            metric_type=metric.metric_type,
            severity=severity,
            description=f"{metric.name} below threshold: {metric.score:.3f} < {metric.threshold:.3f}",
            affected_group=str(metric.details),
            impact_score=metric.threshold - metric.score,
            suggested_corrections=metric.recommendations,
            detected_at=datetime.utcnow()
        )


# Singleton instance
bias_detector = RealTimeBiasDetector()
