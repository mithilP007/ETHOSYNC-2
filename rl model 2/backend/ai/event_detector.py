"""
Real-Time Event Detector for ETHOS-Logic
Multi-source event fusion for weather, traffic, social, and calendar events.
"""

import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
import random

logger = logging.getLogger(__name__)


class EventType(Enum):
    """Categories of detectable events."""
    WEATHER = "weather"
    TRAFFIC = "traffic"
    FESTIVAL = "festival"
    SOCIAL = "social"
    EMERGENCY = "emergency"
    LOCAL = "local"


class EventSeverity(Enum):
    """Severity levels for events."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class DetectedEvent:
    """Represents a detected event."""
    event_id: str
    event_type: EventType
    name: str
    severity: EventSeverity
    location: str
    impact_radius_km: float
    start_time: datetime
    end_time: Optional[datetime]
    affects_delivery: bool
    eta_adjustment: float  # Multiplier (1.0 = no change)
    priority_boost: float  # Additive boost to priority
    description: str
    source: str


class WeatherMonitor:
    """
    Monitors weather conditions and alerts.
    Simulates OpenWeatherMap API integration.
    """
    
    WEATHER_IMPACTS = {
        'clear': {'eta_mult': 1.0, 'severity': 'low', 'affects': False},
        'cloudy': {'eta_mult': 1.0, 'severity': 'low', 'affects': False},
        'light_rain': {'eta_mult': 1.1, 'severity': 'low', 'affects': True},
        'rain': {'eta_mult': 1.3, 'severity': 'medium', 'affects': True},
        'heavy_rain': {'eta_mult': 1.5, 'severity': 'high', 'affects': True},
        'storm': {'eta_mult': 2.0, 'severity': 'critical', 'affects': True},
        'snow': {'eta_mult': 1.6, 'severity': 'high', 'affects': True},
        'fog': {'eta_mult': 1.4, 'severity': 'medium', 'affects': True},
        'extreme_heat': {'eta_mult': 1.1, 'severity': 'medium', 'affects': True},
    }
    
    def check_weather(self, lat: float, lng: float) -> List[DetectedEvent]:
        """Check current weather conditions."""
        events = []
        
        # Simulate weather (in production, call OpenWeatherMap API)
        conditions = random.choice(list(self.WEATHER_IMPACTS.keys()))
        impact = self.WEATHER_IMPACTS[conditions]
        
        if impact['affects']:
            event = DetectedEvent(
                event_id=f"weather_{int(datetime.utcnow().timestamp())}",
                event_type=EventType.WEATHER,
                name=f"Weather: {conditions.replace('_', ' ').title()}",
                severity=EventSeverity(impact['severity']),
                location=f"{lat},{lng}",
                impact_radius_km=20.0,
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=3),
                affects_delivery=True,
                eta_adjustment=impact['eta_mult'],
                priority_boost=0.05 if impact['severity'] == 'high' else 0,
                description=f"Current conditions: {conditions}",
                source="weather_monitor"
            )
            events.append(event)
        
        return events
    
    def check_alerts(self, lat: float, lng: float) -> List[DetectedEvent]:
        """Check for weather alerts."""
        # Simulated - no active alerts most of the time
        if random.random() < 0.05:  # 5% chance of alert
            return [DetectedEvent(
                event_id=f"alert_{int(datetime.utcnow().timestamp())}",
                event_type=EventType.WEATHER,
                name="Weather Alert",
                severity=EventSeverity.HIGH,
                location=f"{lat},{lng}",
                impact_radius_km=50.0,
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=6),
                affects_delivery=True,
                eta_adjustment=1.5,
                priority_boost=0.1,
                description="Weather service advisory in effect",
                source="weather_alerts"
            )]
        return []


class TrafficMonitor:
    """
    Monitors traffic conditions and incidents.
    Simulates Google Maps/TomTom integration.
    """
    
    def check_traffic(self, origin: str, destination: str) -> List[DetectedEvent]:
        """Check traffic conditions on route."""
        events = []
        
        # Simulate traffic conditions
        congestion = random.choice(['low', 'moderate', 'high', 'severe'])
        
        if congestion in ['high', 'severe']:
            severity = EventSeverity.HIGH if congestion == 'severe' else EventSeverity.MEDIUM
            eta_mult = 2.0 if congestion == 'severe' else 1.5
            
            events.append(DetectedEvent(
                event_id=f"traffic_{int(datetime.utcnow().timestamp())}",
                event_type=EventType.TRAFFIC,
                name=f"Traffic Congestion: {congestion.title()}",
                severity=severity,
                location=f"{origin} to {destination}",
                impact_radius_km=5.0,
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=1),
                affects_delivery=True,
                eta_adjustment=eta_mult,
                priority_boost=0,
                description=f"Traffic congestion level: {congestion}",
                source="traffic_monitor"
            ))
        
        return events
    
    def check_incidents(self, origin: str, destination: str) -> List[DetectedEvent]:
        """Check for traffic incidents."""
        events = []
        
        # Simulate incidents (10% chance)
        if random.random() < 0.1:
            incident_types = ['accident', 'road_closure', 'construction']
            incident = random.choice(incident_types)
            
            events.append(DetectedEvent(
                event_id=f"incident_{int(datetime.utcnow().timestamp())}",
                event_type=EventType.TRAFFIC,
                name=f"Traffic Incident: {incident.replace('_', ' ').title()}",
                severity=EventSeverity.MEDIUM,
                location=f"{origin} to {destination}",
                impact_radius_km=2.0,
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=2),
                affects_delivery=True,
                eta_adjustment=1.3,
                priority_boost=0,
                description=f"Traffic incident: {incident}",
                source="traffic_incidents"
            ))
        
        return events


class FestivalCalendar:
    """
    Tracks festivals and cultural events.
    Simulates Google Calendar API integration.
    """
    
    FESTIVALS = {
        1: [{'name': 'New Year', 'days': [1, 2], 'priority_boost': 0.1}],
        3: [{'name': 'Holi', 'days': list(range(8, 15)), 'priority_boost': 0.15}],
        10: [{'name': 'Diwali', 'days': list(range(20, 30)), 'priority_boost': 0.25}],
        11: [{'name': 'Diwali Season', 'days': list(range(1, 10)), 'priority_boost': 0.2}],
        12: [{'name': 'Christmas', 'days': list(range(20, 27)), 'priority_boost': 0.2}],
    }
    
    def check_festivals(self, date: datetime = None) -> List[DetectedEvent]:
        """Check for active festivals."""
        date = date or datetime.utcnow()
        events = []
        
        month_festivals = self.FESTIVALS.get(date.month, [])
        for festival in month_festivals:
            if date.day in festival['days']:
                events.append(DetectedEvent(
                    event_id=f"festival_{festival['name'].lower().replace(' ', '_')}",
                    event_type=EventType.FESTIVAL,
                    name=festival['name'],
                    severity=EventSeverity.LOW,
                    location="nationwide",
                    impact_radius_km=1000.0,
                    start_time=date.replace(day=min(festival['days'])),
                    end_time=date.replace(day=max(festival['days'])),
                    affects_delivery=True,
                    eta_adjustment=1.1,  # Slight delay due to traffic
                    priority_boost=festival['priority_boost'],
                    description=f"Festival season: {festival['name']}",
                    source="festival_calendar"
                ))
        
        return events


class SocialEventListener:
    """
    Monitors social media for local events.
    Simulates Twitter/Facebook streaming API.
    """
    
    KEYWORDS = {
        'emergency': ['accident', 'fire', 'flood', 'earthquake', 'emergency'],
        'traffic': ['roadblock', 'protest', 'parade', 'rally', 'marathon'],
        'local': ['concert', 'sports', 'match', 'event', 'gathering']
    }
    
    def check_social_events(self, location: str) -> List[DetectedEvent]:
        """Check for social media detected events."""
        events = []
        
        # Simulate social event detection (5% chance)
        if random.random() < 0.05:
            event_type = random.choice(list(self.KEYWORDS.keys()))
            keyword = random.choice(self.KEYWORDS[event_type])
            
            severity = EventSeverity.HIGH if event_type == 'emergency' else EventSeverity.MEDIUM
            eta_adj = 1.5 if event_type == 'emergency' else 1.2
            
            events.append(DetectedEvent(
                event_id=f"social_{int(datetime.utcnow().timestamp())}",
                event_type=EventType.SOCIAL,
                name=f"Social Event: {keyword.title()}",
                severity=severity,
                location=location,
                impact_radius_km=5.0,
                start_time=datetime.utcnow(),
                end_time=datetime.utcnow() + timedelta(hours=4),
                affects_delivery=True,
                eta_adjustment=eta_adj,
                priority_boost=0.1 if event_type == 'emergency' else 0,
                description=f"Social media detected: {keyword}",
                source="social_listener"
            ))
        
        return events


class RealTimeEventDetector:
    """
    Main event detector aggregating all sources.
    Runs continuous monitoring with configurable intervals.
    """
    
    def __init__(self):
        self.weather_monitor = WeatherMonitor()
        self.traffic_monitor = TrafficMonitor()
        self.festival_calendar = FestivalCalendar()
        self.social_listener = SocialEventListener()
        
        self.active_events: Dict[str, DetectedEvent] = {}
        self.last_check = datetime.utcnow()
        
        logger.info("RealTimeEventDetector initialized")
    
    def detect_all_events(
        self,
        lat: float,
        lng: float,
        origin: str = "warehouse",
        destination: str = ""
    ) -> Dict[str, Any]:
        """Detect all active events affecting deliveries."""
        
        all_events = []
        
        # Weather events
        weather_events = self.weather_monitor.check_weather(lat, lng)
        weather_events.extend(self.weather_monitor.check_alerts(lat, lng))
        all_events.extend(weather_events)
        
        # Traffic events
        if destination:
            traffic_events = self.traffic_monitor.check_traffic(origin, destination)
            traffic_events.extend(self.traffic_monitor.check_incidents(origin, destination))
            all_events.extend(traffic_events)
        
        # Festival events
        festival_events = self.festival_calendar.check_festivals()
        all_events.extend(festival_events)
        
        # Social events
        social_events = self.social_listener.check_social_events(destination or f"{lat},{lng}")
        all_events.extend(social_events)
        
        # Update active events cache
        for event in all_events:
            self.active_events[event.event_id] = event
        
        # Clean expired events
        self._clean_expired_events()
        
        # Calculate aggregated impact
        total_eta_adjustment = 1.0
        total_priority_boost = 0.0
        highest_severity = EventSeverity.LOW
        
        for event in all_events:
            total_eta_adjustment *= event.eta_adjustment
            total_priority_boost += event.priority_boost
            if self._severity_rank(event.severity) > self._severity_rank(highest_severity):
                highest_severity = event.severity
        
        self.last_check = datetime.utcnow()
        
        return {
            'events': [self._event_to_dict(e) for e in all_events],
            'event_count': len(all_events),
            'highest_severity': highest_severity.value,
            'total_eta_adjustment': round(total_eta_adjustment, 2),
            'total_priority_boost': round(total_priority_boost, 3),
            'affects_delivery': any(e.affects_delivery for e in all_events),
            'last_check': self.last_check.isoformat()
        }
    
    def get_active_events(self) -> List[Dict[str, Any]]:
        """Get all currently active events."""
        self._clean_expired_events()
        return [self._event_to_dict(e) for e in self.active_events.values()]
    
    def get_events_by_type(self, event_type: EventType) -> List[Dict[str, Any]]:
        """Get active events of a specific type."""
        return [
            self._event_to_dict(e) for e in self.active_events.values()
            if e.event_type == event_type
        ]
    
    def calculate_impact_for_route(
        self,
        origin: str,
        destination: str,
        lat: float,
        lng: float
    ) -> Dict[str, Any]:
        """Calculate total event impact for a specific route."""
        events_data = self.detect_all_events(lat, lng, origin, destination)
        
        return {
            'route': f"{origin} → {destination}",
            'events': events_data['events'],
            'eta_multiplier': events_data['total_eta_adjustment'],
            'priority_boost': events_data['total_priority_boost'],
            'severity': events_data['highest_severity'],
            'recommendation': self._generate_recommendation(events_data)
        }
    
    def _generate_recommendation(self, events_data: Dict[str, Any]) -> str:
        """Generate routing recommendation based on events."""
        severity = events_data['highest_severity']
        eta_adj = events_data['total_eta_adjustment']
        
        if severity == 'critical':
            return "⚠️ CRITICAL: Consider delaying non-essential deliveries"
        elif severity == 'high':
            return "⚡ Alert: Plan for significant delays, prioritize urgent items"
        elif eta_adj > 1.3:
            return "ℹ️ Notice: Expect moderate delays, adjust ETAs accordingly"
        else:
            return "✓ Normal: No significant disruptions detected"
    
    def _clean_expired_events(self):
        """Remove expired events from cache."""
        now = datetime.utcnow()
        expired = [
            event_id for event_id, event in self.active_events.items()
            if event.end_time and event.end_time < now
        ]
        for event_id in expired:
            del self.active_events[event_id]
    
    def _severity_rank(self, severity: EventSeverity) -> int:
        """Get numeric rank for severity comparison."""
        ranks = {
            EventSeverity.LOW: 1,
            EventSeverity.MEDIUM: 2,
            EventSeverity.HIGH: 3,
            EventSeverity.CRITICAL: 4
        }
        return ranks.get(severity, 0)
    
    def _event_to_dict(self, event: DetectedEvent) -> Dict[str, Any]:
        """Convert event to dictionary."""
        return {
            'event_id': event.event_id,
            'type': event.event_type.value,
            'name': event.name,
            'severity': event.severity.value,
            'location': event.location,
            'impact_radius_km': event.impact_radius_km,
            'start_time': event.start_time.isoformat(),
            'end_time': event.end_time.isoformat() if event.end_time else None,
            'affects_delivery': event.affects_delivery,
            'eta_adjustment': event.eta_adjustment,
            'priority_boost': event.priority_boost,
            'description': event.description,
            'source': event.source
        }


# Singleton instance
event_detector = RealTimeEventDetector()
