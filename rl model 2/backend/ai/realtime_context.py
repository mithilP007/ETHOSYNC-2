"""
Real-Time Context Fusion Engine for ETHOS-Logic
Implements parallel processing of multiple context sources with attention-based fusion.
Inspired by Amazon's multi-modal transformers approach.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
import random

logger = logging.getLogger(__name__)


@dataclass
class ContextResult:
    """Result from a single context source."""
    source: str
    data: Dict[str, Any]
    confidence: float
    timestamp: datetime
    latency_ms: float


@dataclass
class FusedContext:
    """Combined context from all sources."""
    product_intent: Dict[str, Any]
    regional_context: Dict[str, Any]
    event_context: Dict[str, Any]
    environmental_data: Dict[str, Any]
    fusion_weights: Dict[str, float]
    overall_confidence: float
    processing_time_ms: float


class ProductIntentAnalyzer:
    """
    Analyzes product intent using semantic understanding.
    Simulates DistilBERT-based classification.
    """
    
    INTENT_CATEGORIES = {
        'medical_urgent': ['medicine', 'insulin', 'blood', 'oxygen', 'ventilator', 'dialysis'],
        'medical_routine': ['vitamins', 'supplements', 'bandage', 'thermometer'],
        'perishable_critical': ['frozen', 'ice cream', 'meat', 'seafood', 'dairy'],
        'perishable_standard': ['fruits', 'vegetables', 'bread', 'bakery'],
        'livelihood_tools': ['laptop', 'phone', 'tools', 'equipment', 'machine'],
        'emotional_event': ['gift', 'birthday', 'anniversary', 'wedding', 'celebration'],
        'essential_daily': ['groceries', 'household', 'cleaning', 'toiletries'],
        'convenience': ['electronics', 'clothing', 'accessories', 'books']
    }
    
    def analyze(self, product_name: str, product_category: str = None) -> Dict[str, Any]:
        """Analyze product intent from name and category."""
        name_lower = product_name.lower()
        
        detected_intents = []
        intent_scores = {}
        
        for intent, keywords in self.INTENT_CATEGORIES.items():
            score = 0
            matched_keywords = []
            for keyword in keywords:
                if keyword in name_lower:
                    score += 0.3
                    matched_keywords.append(keyword)
            
            if score > 0:
                intent_scores[intent] = min(score, 1.0)
                detected_intents.append({
                    'intent': intent,
                    'score': intent_scores[intent],
                    'keywords': matched_keywords
                })
        
        # Default to convenience if no match
        if not detected_intents:
            detected_intents.append({'intent': 'convenience', 'score': 0.5, 'keywords': []})
            intent_scores['convenience'] = 0.5
        
        primary_intent = max(detected_intents, key=lambda x: x['score'])
        
        return {
            'primary_intent': primary_intent['intent'],
            'primary_score': primary_intent['score'],
            'all_intents': intent_scores,
            'detected_keywords': primary_intent['keywords'],
            'urgency_level': self._calculate_urgency(primary_intent['intent'])
        }
    
    def _calculate_urgency(self, intent: str) -> str:
        urgency_map = {
            'medical_urgent': 'critical',
            'medical_routine': 'high',
            'perishable_critical': 'high',
            'perishable_standard': 'medium',
            'livelihood_tools': 'medium',
            'emotional_event': 'medium',
            'essential_daily': 'low',
            'convenience': 'low'
        }
        return urgency_map.get(intent, 'low')


class RegionalContextCache:
    """
    In-memory regional context cache.
    Simulates Redis cache with TTL.
    """
    
    def __init__(self, ttl_seconds: int = 300):
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.ttl = ttl_seconds
        self.timestamps: Dict[str, datetime] = {}
    
    def get(self, region_key: str) -> Optional[Dict[str, Any]]:
        """Get cached regional context if not expired."""
        if region_key in self.cache:
            if datetime.utcnow() - self.timestamps[region_key] < timedelta(seconds=self.ttl):
                return self.cache[region_key]
            else:
                del self.cache[region_key]
                del self.timestamps[region_key]
        return None
    
    def set(self, region_key: str, data: Dict[str, Any]):
        """Cache regional context."""
        self.cache[region_key] = data
        self.timestamps[region_key] = datetime.utcnow()
    
    def get_or_compute(self, region_key: str, compute_fn) -> Dict[str, Any]:
        """Get from cache or compute and cache."""
        cached = self.get(region_key)
        if cached:
            return cached
        
        computed = compute_fn(region_key)
        self.set(region_key, computed)
        return computed


class TemporalEventDetector:
    """
    Detects temporal events affecting deliveries.
    Simulates graph neural network for event patterns.
    """
    
    KNOWN_EVENTS = {
        'festivals': ['diwali', 'christmas', 'eid', 'holi', 'new year', 'thanksgiving'],
        'weather': ['rain', 'storm', 'flood', 'heat wave', 'snow'],
        'traffic': ['accident', 'road closure', 'construction', 'parade'],
        'social': ['protest', 'rally', 'concert', 'sports event', 'election']
    }
    
    def detect_events(self, location: str, timestamp: datetime = None) -> Dict[str, Any]:
        """Detect active events for a location."""
        timestamp = timestamp or datetime.utcnow()
        
        # Simulate event detection based on time patterns
        hour = timestamp.hour
        day_of_week = timestamp.weekday()
        month = timestamp.month
        
        detected_events = []
        
        # Festival detection (simulated)
        if month == 10 or month == 11:  # Diwali season
            detected_events.append({
                'type': 'festival',
                'name': 'Diwali Season',
                'impact': 'high',
                'affects_delivery': True,
                'priority_boost': 0.2
            })
        
        if month == 12:  # Christmas
            detected_events.append({
                'type': 'festival',
                'name': 'Holiday Season',
                'impact': 'high',
                'affects_delivery': True,
                'priority_boost': 0.15
            })
        
        # Rush hour detection
        if (7 <= hour <= 10) or (17 <= hour <= 20):
            detected_events.append({
                'type': 'traffic',
                'name': 'Rush Hour',
                'impact': 'medium',
                'affects_delivery': True,
                'eta_adjustment': 1.3  # 30% longer
            })
        
        # Weekend patterns
        if day_of_week >= 5:
            detected_events.append({
                'type': 'temporal',
                'name': 'Weekend',
                'impact': 'low',
                'affects_delivery': False,
                'priority_boost': 0
            })
        
        return {
            'location': location,
            'timestamp': timestamp.isoformat(),
            'events': detected_events,
            'event_count': len(detected_events),
            'highest_impact': max((e['impact'] for e in detected_events), default='none')
        }


class EnvironmentalDataProvider:
    """
    Provides environmental data (weather, traffic, etc.)
    Uses mock data with realistic patterns.
    """
    
    def get_weather(self, lat: float, lng: float) -> Dict[str, Any]:
        """Get current weather for location."""
        # Simulated weather data
        return {
            'temperature': random.randint(15, 35),
            'humidity': random.randint(40, 90),
            'conditions': random.choice(['clear', 'cloudy', 'light_rain', 'sunny']),
            'wind_speed': random.randint(5, 25),
            'precipitation_prob': random.randint(0, 100),
            'alerts': [],
            'delivery_safe': True
        }
    
    def get_traffic(self, origin: str, destination: str) -> Dict[str, Any]:
        """Get traffic conditions for route."""
        congestion_level = random.choice(['low', 'moderate', 'high', 'severe'])
        base_multiplier = {'low': 1.0, 'moderate': 1.2, 'high': 1.5, 'severe': 2.0}
        
        return {
            'congestion_level': congestion_level,
            'eta_multiplier': base_multiplier[congestion_level],
            'incidents': [],
            'alternate_routes_available': congestion_level in ['high', 'severe'],
            'real_time': True
        }
    
    def get_air_quality(self, lat: float, lng: float) -> Dict[str, Any]:
        """Get air quality index."""
        aqi = random.randint(20, 200)
        return {
            'aqi': aqi,
            'category': 'good' if aqi < 50 else 'moderate' if aqi < 100 else 'unhealthy',
            'outdoor_delivery_safe': aqi < 150
        }


class AttentionFusion:
    """
    Fuses multiple context sources using attention mechanism.
    Weights different sources based on relevance.
    """
    
    DEFAULT_WEIGHTS = {
        'product_intent': 0.35,
        'regional_context': 0.25,
        'event_context': 0.25,
        'environmental': 0.15
    }
    
    def fuse(
        self,
        product_data: Dict[str, Any],
        regional_data: Dict[str, Any],
        event_data: Dict[str, Any],
        environmental_data: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate dynamic attention weights based on context."""
        weights = self.DEFAULT_WEIGHTS.copy()
        
        # Boost product weight for urgent items
        if product_data.get('urgency_level') == 'critical':
            weights['product_intent'] = 0.5
            weights['regional_context'] = 0.2
            weights['event_context'] = 0.2
            weights['environmental'] = 0.1
        
        # Boost event weight during festivals
        if event_data.get('highest_impact') == 'high':
            weights['event_context'] = 0.35
            weights['product_intent'] = 0.3
            weights['regional_context'] = 0.2
            weights['environmental'] = 0.15
        
        # Boost environmental weight during bad weather
        if not environmental_data.get('weather', {}).get('delivery_safe', True):
            weights['environmental'] = 0.3
            weights['product_intent'] = 0.3
            weights['regional_context'] = 0.2
            weights['event_context'] = 0.2
        
        # Normalize weights
        total = sum(weights.values())
        return {k: v / total for k, v in weights.items()}


class RealTimeContextFusion:
    """
    Main context fusion engine.
    Processes package data through multiple context sources in parallel.
    Target latency: <100ms
    """
    
    def __init__(self):
        self.product_analyzer = ProductIntentAnalyzer()
        self.regional_cache = RegionalContextCache(ttl_seconds=300)
        self.event_detector = TemporalEventDetector()
        self.environmental_provider = EnvironmentalDataProvider()
        self.attention_fusion = AttentionFusion()
        
        logger.info("RealTimeContextFusion initialized")
    
    async def process_package(self, package_data: Dict[str, Any]) -> FusedContext:
        """
        Process package through all context sources in parallel.
        Returns fused context with attention weights.
        """
        start_time = datetime.utcnow()
        
        # Extract package info
        product_name = package_data.get('product_name', '')
        destination = package_data.get('destination_address', '')
        lat = package_data.get('lat', 0)
        lng = package_data.get('lng', 0)
        
        # Run all context gathering in parallel
        tasks = [
            self._analyze_product(product_name),
            self._get_regional_context(destination),
            self._detect_events(destination),
            self._get_environmental_data(lat, lng, destination)
        ]
        
        results = await asyncio.gather(*tasks)
        product_result, regional_result, event_result, env_result = results
        
        # Calculate fusion weights
        fusion_weights = self.attention_fusion.fuse(
            product_result, regional_result, event_result, env_result
        )
        
        # Calculate overall confidence
        confidence_scores = [
            product_result.get('primary_score', 0.5),
            regional_result.get('confidence', 0.7),
            0.8 if event_result.get('event_count', 0) > 0 else 0.9,
            0.85  # Environmental data confidence
        ]
        overall_confidence = sum(
            c * w for c, w in zip(confidence_scores, fusion_weights.values())
        )
        
        processing_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return FusedContext(
            product_intent=product_result,
            regional_context=regional_result,
            event_context=event_result,
            environmental_data=env_result,
            fusion_weights=fusion_weights,
            overall_confidence=overall_confidence,
            processing_time_ms=processing_time
        )
    
    async def _analyze_product(self, product_name: str) -> Dict[str, Any]:
        """Analyze product intent."""
        # Simulate async processing
        await asyncio.sleep(0.01)  # 10ms simulated latency
        return self.product_analyzer.analyze(product_name)
    
    async def _get_regional_context(self, destination: str) -> Dict[str, Any]:
        """Get regional context with caching."""
        await asyncio.sleep(0.005)  # 5ms simulated latency
        
        region_key = destination.split(',')[-1].strip() if destination else 'default'
        
        def compute_regional(key):
            return {
                'region': key,
                'population_density': random.choice(['high', 'medium', 'low']),
                'infrastructure_quality': random.choice(['excellent', 'good', 'moderate']),
                'typical_delivery_time': random.randint(30, 120),
                'special_requirements': [],
                'confidence': 0.75
            }
        
        return self.regional_cache.get_or_compute(region_key, compute_regional)
    
    async def _detect_events(self, location: str) -> Dict[str, Any]:
        """Detect temporal events."""
        await asyncio.sleep(0.015)  # 15ms simulated latency
        return self.event_detector.detect_events(location)
    
    async def _get_environmental_data(
        self, lat: float, lng: float, destination: str
    ) -> Dict[str, Any]:
        """Get environmental data."""
        await asyncio.sleep(0.02)  # 20ms simulated latency
        
        return {
            'weather': self.environmental_provider.get_weather(lat, lng),
            'traffic': self.environmental_provider.get_traffic('warehouse', destination),
            'air_quality': self.environmental_provider.get_air_quality(lat, lng)
        }


# Singleton instance
context_fusion_engine = RealTimeContextFusion()
