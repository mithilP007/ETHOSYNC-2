"""
Real-Time Dynamic Ethical Scoring System for ETHOS-Logic
Multi-dimensional scoring with operational, community, and emotional factors.
Combines Amazon's utility, Flipkart's community, and Myntra's emotional intelligence.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime
import math

logger = logging.getLogger(__name__)


@dataclass
class ScoringResult:
    """Complete scoring result with all components."""
    final_score: float
    operational_score: float
    ethical_boost: float
    components: Dict[str, float]
    explanation: str
    factors: List[Dict[str, Any]]
    timestamp: datetime


class OperationalScorer:
    """
    Amazon-inspired operational/utility-based scoring.
    Focuses on efficiency, distance, and time optimization.
    """
    
    def calculate(
        self,
        distance_km: float,
        time_window_hours: float,
        traffic_multiplier: float = 1.0,
        vehicle_capacity_used: float = 0.5
    ) -> Dict[str, Any]:
        """Calculate operational efficiency score."""
        
        # Distance score (closer = higher score)
        distance_score = max(0, 1 - (distance_km / 50))  # Normalize to 50km max
        
        # Time window score (tighter window = higher priority)
        time_score = max(0, 1 - (time_window_hours / 24))  # Normalize to 24h
        
        # Traffic adjustment
        traffic_penalty = (traffic_multiplier - 1) * 0.3
        
        # Capacity optimization bonus
        capacity_bonus = vehicle_capacity_used * 0.1
        
        # Combined operational score
        base_score = (distance_score * 0.4 + time_score * 0.6)
        adjusted_score = base_score - traffic_penalty + capacity_bonus
        
        return {
            'score': max(0, min(1, adjusted_score)),
            'distance_component': distance_score,
            'time_component': time_score,
            'traffic_penalty': traffic_penalty,
            'capacity_bonus': capacity_bonus,
            'reasoning': self._generate_reasoning(distance_km, time_window_hours)
        }
    
    def _generate_reasoning(self, distance: float, time_window: float) -> str:
        if distance < 5:
            dist_note = "Very close destination"
        elif distance < 15:
            dist_note = "Moderate distance"
        else:
            dist_note = "Far destination"
        
        if time_window < 2:
            time_note = "urgent delivery window"
        elif time_window < 6:
            time_note = "standard delivery window"
        else:
            time_note = "flexible delivery window"
        
        return f"{dist_note} with {time_note}."


class CommunityScorer:
    """
    Flipkart-inspired community awareness scoring.
    Considers local events, festivals, and community impact.
    """
    
    FESTIVAL_BOOST = {
        'diwali': 0.25,
        'christmas': 0.2,
        'eid': 0.2,
        'holi': 0.15,
        'new_year': 0.15,
        'thanksgiving': 0.15,
        'default': 0.1
    }
    
    def calculate(
        self,
        destination: str,
        local_events: List[Dict[str, Any]],
        is_rural: bool = False,
        underserved_area: bool = False
    ) -> Dict[str, Any]:
        """Calculate community impact score."""
        
        base_score = 1.0
        boosts = []
        
        # Festival boost
        festival_events = [e for e in local_events if e.get('type') == 'festival']
        if festival_events:
            festival_name = festival_events[0].get('name', '').lower()
            boost = self.FESTIVAL_BOOST.get(festival_name, self.FESTIVAL_BOOST['default'])
            base_score += boost
            boosts.append({
                'type': 'festival',
                'name': festival_name,
                'boost': boost,
                'reason': f"Festival season delivery - community expectation high"
            })
        
        # Rural area support
        if is_rural:
            rural_boost = 0.15
            base_score += rural_boost
            boosts.append({
                'type': 'rural_support',
                'boost': rural_boost,
                'reason': "Supporting rural accessibility"
            })
        
        # Underserved area priority
        if underserved_area:
            underserved_boost = 0.2
            base_score += underserved_boost
            boosts.append({
                'type': 'equity',
                'boost': underserved_boost,
                'reason': "Prioritizing underserved community"
            })
        
        return {
            'score': base_score,
            'boosts': boosts,
            'total_boost': base_score - 1.0,
            'reasoning': self._generate_reasoning(boosts)
        }
    
    def _generate_reasoning(self, boosts: List[Dict]) -> str:
        if not boosts:
            return "Standard community impact."
        
        reasons = [b['reason'] for b in boosts]
        return " + ".join(reasons)


class EmotionalScorer:
    """
    Myntra-inspired emotional intelligence scoring.
    Considers emotional value, gift occasions, and customer sentiment.
    """
    
    EMOTIONAL_TRIGGERS = {
        'gift': 0.25,
        'birthday': 0.3,
        'anniversary': 0.3,
        'wedding': 0.35,
        'celebration': 0.2,
        'surprise': 0.25,
        'urgent': 0.2,
        'important': 0.15
    }
    
    TIME_SENSITIVITY = {
        'morning_rush': (7, 10, 0.1),    # hour_start, hour_end, boost
        'evening_event': (17, 21, 0.15),  # Events often in evening
        'weekend': (0, 24, 0.1)           # Weekend deliveries more emotional
    }
    
    def calculate(
        self,
        product_type: str,
        order_notes: str = "",
        time_of_day: int = 12,
        day_of_week: int = 2,  # 0=Monday, 6=Sunday
        is_repeat_customer: bool = False
    ) -> Dict[str, Any]:
        """Calculate emotional value score."""
        
        base_score = 0.0
        triggers = []
        
        # Check product type and notes for emotional triggers
        combined_text = f"{product_type} {order_notes}".lower()
        
        for trigger, boost in self.EMOTIONAL_TRIGGERS.items():
            if trigger in combined_text:
                base_score += boost
                triggers.append({
                    'trigger': trigger,
                    'boost': boost,
                    'source': 'product' if trigger in product_type.lower() else 'notes'
                })
        
        # Time-based emotional boost
        is_weekend = day_of_week >= 5
        if is_weekend:
            weekend_boost = 0.1
            base_score += weekend_boost
            triggers.append({
                'trigger': 'weekend',
                'boost': weekend_boost,
                'source': 'temporal'
            })
        
        # Evening event timing
        if 17 <= time_of_day <= 21:
            evening_boost = 0.05
            base_score += evening_boost
            triggers.append({
                'trigger': 'evening_delivery',
                'boost': evening_boost,
                'source': 'temporal'
            })
        
        # Repeat customer loyalty
        if is_repeat_customer:
            loyalty_boost = 0.1
            base_score += loyalty_boost
            triggers.append({
                'trigger': 'loyal_customer',
                'boost': loyalty_boost,
                'source': 'customer'
            })
        
        return {
            'score': min(base_score, 1.0),  # Cap at 1.0
            'triggers': triggers,
            'emotional_value': 'high' if base_score > 0.3 else 'medium' if base_score > 0.1 else 'low',
            'reasoning': self._generate_reasoning(triggers)
        }
    
    def _generate_reasoning(self, triggers: List[Dict]) -> str:
        if not triggers:
            return "Standard emotional value."
        
        trigger_names = [t['trigger'].replace('_', ' ').title() for t in triggers]
        return f"Emotional factors: {', '.join(trigger_names)}."


class MedicalUrgencyCalculator:
    """
    Calculates medical urgency with weather and location context.
    """
    
    MEDICAL_CATEGORIES = {
        'life_critical': {
            'keywords': ['blood', 'plasma', 'organ', 'antidote', 'emergency'],
            'base_urgency': 1.0,
            'weather_sensitive': True
        },
        'time_sensitive': {
            'keywords': ['insulin', 'dialysis', 'oxygen', 'ventilator', 'vaccine'],
            'base_urgency': 0.9,
            'weather_sensitive': True
        },
        'chronic_care': {
            'keywords': ['medicine', 'prescription', 'medication', 'inhaler'],
            'base_urgency': 0.7,
            'weather_sensitive': False
        },
        'health_supplies': {
            'keywords': ['bandage', 'thermometer', 'sanitizer', 'mask'],
            'base_urgency': 0.4,
            'weather_sensitive': False
        }
    }
    
    def calculate(
        self,
        product_type: str,
        weather_conditions: Dict[str, Any],
        recipient_location_type: str = 'urban'
    ) -> Dict[str, Any]:
        """Calculate medical urgency boost."""
        
        product_lower = product_type.lower()
        detected_category = None
        matched_keyword = None
        
        for category, config in self.MEDICAL_CATEGORIES.items():
            for keyword in config['keywords']:
                if keyword in product_lower:
                    detected_category = category
                    matched_keyword = keyword
                    break
            if detected_category:
                break
        
        if not detected_category:
            return {
                'is_medical': False,
                'urgency_boost': 1.0,
                'category': None,
                'reasoning': "Non-medical item."
            }
        
        config = self.MEDICAL_CATEGORIES[detected_category]
        base_urgency = config['base_urgency']
        
        # Weather adjustment for sensitive items
        weather_boost = 0
        if config['weather_sensitive']:
            conditions = weather_conditions.get('conditions', 'clear')
            if conditions in ['rain', 'storm', 'extreme_heat']:
                weather_boost = 0.1
        
        # Location adjustment
        location_boost = 0.1 if recipient_location_type == 'rural' else 0
        
        total_boost = 1 + base_urgency + weather_boost + location_boost
        
        return {
            'is_medical': True,
            'category': detected_category,
            'matched_keyword': matched_keyword,
            'urgency_boost': total_boost,
            'base_urgency': base_urgency,
            'weather_boost': weather_boost,
            'location_boost': location_boost,
            'reasoning': f"Medical item ({detected_category}): {matched_keyword} detected."
        }


class RealTimeScoringEngine:
    """
    Main scoring engine combining all scoring dimensions.
    Updates every 30 seconds for real-time responsiveness.
    """
    
    def __init__(self):
        self.operational_scorer = OperationalScorer()
        self.community_scorer = CommunityScorer()
        self.emotional_scorer = EmotionalScorer()
        self.medical_calculator = MedicalUrgencyCalculator()
        
        self.last_update = datetime.utcnow()
        self.update_interval_seconds = 30
        
        logger.info("RealTimeScoringEngine initialized")
    
    def calculate_priority(
        self,
        package: Dict[str, Any],
        current_context: Dict[str, Any]
    ) -> ScoringResult:
        """
        Calculate comprehensive priority score for a package.
        Combines operational, community, and emotional factors.
        """
        
        # Extract package data
        product_name = package.get('product_name', '')
        product_type = package.get('product_type', product_name)
        order_notes = package.get('order_notes', '')
        distance = package.get('distance_km', 10)
        time_window = package.get('time_window_hours', 24)
        
        # Extract context data
        traffic = current_context.get('traffic', {})
        weather = current_context.get('weather', {})
        events = current_context.get('events', [])
        
        components = {}
        factors = []
        
        # 1. Operational Score (Amazon-inspired)
        operational = self.operational_scorer.calculate(
            distance_km=distance,
            time_window_hours=time_window,
            traffic_multiplier=traffic.get('eta_multiplier', 1.0)
        )
        components['operational'] = operational['score']
        factors.append({
            'name': 'Operational Efficiency',
            'score': operational['score'],
            'reasoning': operational['reasoning']
        })
        
        # 2. Community Score (Flipkart-inspired)
        is_rural = current_context.get('region', {}).get('population_density') == 'low'
        underserved = current_context.get('region', {}).get('underserved', False)
        
        community = self.community_scorer.calculate(
            destination=package.get('destination_address', ''),
            local_events=events if isinstance(events, list) else events.get('events', []),
            is_rural=is_rural,
            underserved_area=underserved
        )
        components['community'] = community['score']
        factors.append({
            'name': 'Community Impact',
            'score': community['score'],
            'reasoning': community['reasoning']
        })
        
        # 3. Emotional Score (Myntra-inspired)
        now = datetime.utcnow()
        emotional = self.emotional_scorer.calculate(
            product_type=product_type,
            order_notes=order_notes,
            time_of_day=now.hour,
            day_of_week=now.weekday(),
            is_repeat_customer=package.get('is_repeat_customer', False)
        )
        components['emotional'] = emotional['score']
        factors.append({
            'name': 'Emotional Value',
            'score': emotional['score'],
            'reasoning': emotional['reasoning']
        })
        
        # 4. Medical Urgency Boost
        medical = self.medical_calculator.calculate(
            product_type=product_type,
            weather_conditions=weather,
            recipient_location_type='rural' if is_rural else 'urban'
        )
        components['medical_boost'] = medical['urgency_boost']
        if medical['is_medical']:
            factors.append({
                'name': 'Medical Urgency',
                'score': medical['urgency_boost'],
                'reasoning': medical['reasoning']
            })
        
        # Calculate ethical boost (combination of community + emotional + medical)
        ethical_boost = (
            (community['score'] - 1) * 0.4 +  # Community contribution
            emotional['score'] * 0.3 +          # Emotional contribution
            (medical['urgency_boost'] - 1) * 0.3  # Medical contribution
        )
        ethical_boost = max(0, ethical_boost) + 1.0
        components['ethical_boost'] = ethical_boost
        
        # Final score = operational * ethical_boost
        final_score = components['operational'] * ethical_boost
        final_score = max(0, min(1, final_score))  # Clamp to [0, 1]
        
        # Generate explanation
        explanation = self._generate_explanation(
            final_score, components, factors, package
        )
        
        return ScoringResult(
            final_score=final_score,
            operational_score=components['operational'],
            ethical_boost=ethical_boost,
            components=components,
            explanation=explanation,
            factors=factors,
            timestamp=datetime.utcnow()
        )
    
    def _generate_explanation(
        self,
        final_score: float,
        components: Dict[str, float],
        factors: List[Dict],
        package: Dict[str, Any]
    ) -> str:
        """Generate human-readable scoring explanation."""
        
        product_name = package.get('product_name', 'Package')
        
        if final_score > 0.8:
            priority_level = "CRITICAL"
        elif final_score > 0.6:
            priority_level = "HIGH"
        elif final_score > 0.4:
            priority_level = "MEDIUM"
        else:
            priority_level = "STANDARD"
        
        factor_notes = [f"{f['name']}: {f['reasoning']}" for f in factors[:3]]
        
        return (
            f"'{product_name}' scored {final_score:.2f} ({priority_level} priority). "
            f"Ethical boost: {components['ethical_boost']:.2f}x. "
            f"Key factors: {'; '.join(factor_notes)}"
        )
    
    def should_refresh(self) -> bool:
        """Check if scoring context should be refreshed."""
        elapsed = (datetime.utcnow() - self.last_update).total_seconds()
        return elapsed >= self.update_interval_seconds
    
    def mark_refreshed(self):
        """Mark that scoring context was refreshed."""
        self.last_update = datetime.utcnow()


# Singleton instance
realtime_scoring_engine = RealTimeScoringEngine()
