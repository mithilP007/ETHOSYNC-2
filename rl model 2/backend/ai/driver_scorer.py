"""
Driver Ethics Scorer for ETHOS-Logic
Gamified driver performance and ethics tracking.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class DeliveryEvent:
    """Represents a delivery event for scoring."""
    delivery_id: str
    driver_id: str
    timestamp: datetime
    was_on_time: bool
    delay_minutes: int
    priority_respected: bool
    customer_rating: Optional[float]
    handling_issues: List[str]
    ethical_override_used: bool
    distance_km: float
    duration_mins: float


class DriverEthicsScorer:
    """Main driver scoring system with gamification."""
    
    TIER_THRESHOLDS = {'platinum': 0.95, 'gold': 0.85, 'silver': 0.75, 'bronze': 0.60}
    
    def __init__(self):
        self.driver_data: Dict[str, Dict[str, Any]] = {}
        self.leaderboard: Dict[str, float] = {}
        logger.info("DriverEthicsScorer initialized")
    
    def score_delivery(self, event: DeliveryEvent) -> Dict[str, Any]:
        """Score a single delivery event."""
        scores = {
            'punctuality': 1.0 if event.was_on_time else max(0.3, 1.0 - event.delay_minutes * 0.02),
            'care_handling': max(0.2, 1.0 - len(event.handling_issues) * 0.2),
            'ethical_choices': 1.0 if event.priority_respected else 0.7,
            'customer_feedback': (event.customer_rating - 1) / 4 if event.customer_rating else 0.8,
            'efficiency': self._calc_efficiency(event.distance_km, event.duration_mins)
        }
        
        weights = {'punctuality': 0.25, 'care_handling': 0.20, 'ethical_choices': 0.25,
                   'customer_feedback': 0.20, 'efficiency': 0.10}
        total = sum(scores[k] * weights[k] for k in weights)
        
        self._update_driver(event.driver_id, total, scores)
        return {'driver_id': event.driver_id, 'total_score': round(total, 3), 'scores': scores}
    
    def get_driver_dashboard(self, driver_id: str) -> Dict[str, Any]:
        """Get driver dashboard data."""
        data = self.driver_data.get(driver_id, self._default_data())
        tier = self._get_tier(data['total_score'])
        rank = self._get_rank(driver_id)
        
        return {
            'driver_id': driver_id,
            'score': round(data['total_score'] * 100),
            'tier': tier.upper(),
            'rank': rank,
            'badges': data['badges'],
            'incentive': round(100 * {'platinum': 2, 'gold': 1.5, 'silver': 1.2}.get(tier, 1) + data['deliveries'] * 2, 2),
            'deliveries_today': data['deliveries'],
            'streak_days': data['streak'],
            'category_scores': {k: round(v * 100) for k, v in data['category_scores'].items()}
        }
    
    def get_leaderboard(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get top drivers."""
        sorted_lb = sorted(self.leaderboard.items(), key=lambda x: x[1], reverse=True)
        return [{'rank': i+1, 'driver_id': d, 'score': round(s, 3)} for i, (d, s) in enumerate(sorted_lb[:limit])]
    
    def _calc_efficiency(self, distance: float, duration: float) -> float:
        expected = (distance / 25) * 60 + 5
        return 1.0 if duration <= expected else max(0.4, 1.0 - (duration - expected) * 0.01)
    
    def _get_tier(self, score: float) -> str:
        for tier, thresh in self.TIER_THRESHOLDS.items():
            if score >= thresh:
                return tier
        return 'standard'
    
    def _get_rank(self, driver_id: str) -> int:
        sorted_lb = sorted(self.leaderboard.items(), key=lambda x: x[1], reverse=True)
        for i, (d, _) in enumerate(sorted_lb):
            if d == driver_id:
                return i + 1
        return len(sorted_lb) + 1
    
    def _update_driver(self, driver_id: str, score: float, categories: Dict[str, float]):
        if driver_id not in self.driver_data:
            self.driver_data[driver_id] = self._default_data()
        data = self.driver_data[driver_id]
        n = data['deliveries']
        data['total_score'] = (data['total_score'] * n + score) / (n + 1)
        for k, v in categories.items():
            old = data['category_scores'].get(k, 0)
            data['category_scores'][k] = (old * n + v) / (n + 1)
        data['deliveries'] += 1
        data['last_updated'] = datetime.utcnow()
        self.leaderboard[driver_id] = data['total_score']
        
        # Award badges
        if data['total_score'] >= 0.95 and 'ethical_champion' not in data['badges']:
            data['badges'].append('ethical_champion')
        if data['deliveries'] >= 100 and 'centurion' not in data['badges']:
            data['badges'].append('centurion')
    
    def _default_data(self) -> Dict[str, Any]:
        return {
            'total_score': 0.8, 'category_scores': {k: 0.8 for k in ['punctuality', 'care_handling', 
                'ethical_choices', 'customer_feedback', 'efficiency']},
            'badges': [], 'deliveries': 0, 'streak': 1, 'last_updated': datetime.utcnow()
        }


driver_scorer = DriverEthicsScorer()
