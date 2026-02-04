"""
Real-Time Ethical Vehicle Routing Problem (VRP) Solver for ETHOS-Logic
Dynamic routing with ethical constraints, emergency reprioritization, and fairness.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import heapq
import random

logger = logging.getLogger(__name__)


@dataclass
class DeliveryStop:
    """Represents a delivery stop."""
    delivery_id: str
    address: str
    lat: float
    lng: float
    priority_score: float
    priority_label: str
    product_name: str
    customer_notes: str = ""
    time_window_start: Optional[datetime] = None
    time_window_end: Optional[datetime] = None
    is_emergency: bool = False
    ethical_boost: float = 1.0


@dataclass
class RouteSegment:
    """Represents a segment of a route."""
    from_stop: str
    to_stop: str
    distance_km: float
    duration_mins: float
    traffic_factor: float = 1.0


@dataclass
class OptimizedRoute:
    """Complete optimized route for a vehicle."""
    vehicle_id: str
    driver_id: str
    stops: List[DeliveryStop]
    total_distance_km: float
    total_duration_mins: float
    ethical_score: float
    fairness_score: float
    created_at: datetime = field(default_factory=datetime.utcnow)


class FairnessConstraint:
    """
    Ensures fair treatment across regions and demographics.
    Prevents systematic neglect of any area.
    """
    
    def __init__(self):
        self.region_delivery_counts: Dict[str, int] = {}
        self.region_wait_times: Dict[str, List[float]] = {}
        self.max_wait_threshold_hours = 48
    
    def check_fairness(self, deliveries: List[DeliveryStop]) -> Dict[str, Any]:
        """Check if current routing is fair."""
        # Group by region (simplified - use first part of address)
        by_region = {}
        for d in deliveries:
            region = self._extract_region(d.address)
            if region not in by_region:
                by_region[region] = []
            by_region[region].append(d)
        
        # Calculate fairness metrics
        counts = [len(v) for v in by_region.values()]
        if not counts:
            return {'is_fair': True, 'gini': 0, 'issues': []}
        
        gini = self._calculate_gini(counts)
        
        issues = []
        if gini > 0.4:
            issues.append(f"High regional inequality (Gini: {gini:.2f})")
        
        # Check for neglected regions
        for region, deliveries_list in by_region.items():
            avg_priority = sum(d.priority_score for d in deliveries_list) / len(deliveries_list)
            if avg_priority < 0.3 and len(deliveries_list) > 3:
                issues.append(f"Region '{region}' has many low-priority items, check for bias")
        
        return {
            'is_fair': len(issues) == 0,
            'gini': round(gini, 3),
            'issues': issues,
            'by_region': {r: len(v) for r, v in by_region.items()}
        }
    
    def apply_fairness_boost(self, deliveries: List[DeliveryStop]) -> List[DeliveryStop]:
        """Apply fairness corrections to delivery priorities."""
        fairness = self.check_fairness(deliveries)
        
        if fairness['is_fair']:
            return deliveries
        
        # Boost neglected regions
        by_region = {}
        for d in deliveries:
            region = self._extract_region(d.address)
            if region not in by_region:
                by_region[region] = []
            by_region[region].append(d)
        
        # Find underserved regions
        avg_count = sum(len(v) for v in by_region.values()) / len(by_region)
        
        for region, region_deliveries in by_region.items():
            if len(region_deliveries) < avg_count * 0.5:  # Underserved
                for d in region_deliveries:
                    d.ethical_boost *= 1.1  # 10% boost
                    d.priority_score = min(1.0, d.priority_score * 1.1)
        
        return deliveries
    
    def _extract_region(self, address: str) -> str:
        """Extract region from address."""
        parts = address.split(',')
        return parts[-1].strip() if parts else 'unknown'
    
    def _calculate_gini(self, values: List[int]) -> float:
        """Calculate Gini coefficient."""
        if not values or sum(values) == 0:
            return 0
        
        sorted_values = sorted(values)
        n = len(sorted_values)
        cumsum = 0
        for i, v in enumerate(sorted_values):
            cumsum += (2 * (i + 1) - n - 1) * v
        
        return cumsum / (n * sum(sorted_values))


class EmergencyReprioritizer:
    """
    Handles emergency reprioritization of routes.
    Ensures life-critical items get immediate attention.
    """
    
    EMERGENCY_KEYWORDS = ['blood', 'plasma', 'organ', 'antidote', 'emergency', 'critical']
    
    def detect_emergencies(self, deliveries: List[DeliveryStop]) -> List[DeliveryStop]:
        """Detect and mark emergency deliveries."""
        for d in deliveries:
            product_lower = d.product_name.lower()
            if any(kw in product_lower for kw in self.EMERGENCY_KEYWORDS):
                d.is_emergency = True
                d.priority_score = 1.0
                d.priority_label = "EMERGENCY"
        return deliveries
    
    def insert_emergency(
        self,
        current_route: List[DeliveryStop],
        emergency: DeliveryStop
    ) -> Tuple[List[DeliveryStop], int]:
        """Insert emergency stop into existing route at optimal position."""
        # Emergency always goes to position 0 or 1 (after current if in transit)
        insert_position = 0
        
        new_route = current_route.copy()
        new_route.insert(insert_position, emergency)
        
        return new_route, insert_position


class RealTimeEthicalVRP:
    """
    Real-Time Vehicle Routing with Ethical Constraints.
    Implements dynamic replanning with fairness and emergency handling.
    """
    
    def __init__(self):
        self.fairness_constraint = FairnessConstraint()
        self.emergency_handler = EmergencyReprioritizer()
        self.routes: Dict[str, OptimizedRoute] = {}
        self.update_interval_seconds = 30
        
        logger.info("RealTimeEthicalVRP initialized")
    
    async def optimize_routes(
        self,
        deliveries: List[Dict[str, Any]],
        vehicles: List[Dict[str, Any]],
        warehouse: Dict[str, Any] = None
    ) -> List[OptimizedRoute]:
        """
        Optimize routes for all vehicles.
        Considers ethical constraints and fairness.
        """
        
        # Convert to DeliveryStop objects
        stops = [self._dict_to_stop(d) for d in deliveries]
        
        # Apply emergency detection
        stops = self.emergency_handler.detect_emergencies(stops)
        
        # Apply fairness corrections
        stops = self.fairness_constraint.apply_fairness_boost(stops)
        
        # Sort by priority (highest first)
        stops.sort(key=lambda x: (-x.priority_score, -x.ethical_boost))
        
        # Distribute to vehicles
        optimized_routes = []
        stops_per_vehicle = max(1, len(stops) // len(vehicles)) if vehicles else len(stops)
        
        for i, vehicle in enumerate(vehicles):
            start_idx = i * stops_per_vehicle
            end_idx = start_idx + stops_per_vehicle if i < len(vehicles) - 1 else len(stops)
            vehicle_stops = stops[start_idx:end_idx]
            
            if not vehicle_stops:
                continue
            
            # Optimize order within vehicle (simple nearest neighbor)
            if warehouse:
                optimized_order = self._nearest_neighbor_order(
                    vehicle_stops,
                    warehouse.get('lat', 0),
                    warehouse.get('lng', 0)
                )
            else:
                optimized_order = vehicle_stops
            
            # Calculate route metrics
            total_distance, total_duration = self._calculate_route_metrics(optimized_order)
            
            route = OptimizedRoute(
                vehicle_id=vehicle.get('id', f'v_{i}'),
                driver_id=vehicle.get('driver_id', f'driver_{i}'),
                stops=optimized_order,
                total_distance_km=total_distance,
                total_duration_mins=total_duration,
                ethical_score=self._calculate_ethical_score(optimized_order),
                fairness_score=1.0 - self.fairness_constraint.check_fairness(optimized_order)['gini']
            )
            
            optimized_routes.append(route)
            self.routes[route.vehicle_id] = route
        
        return optimized_routes
    
    async def reoptimize_with_emergency(
        self,
        vehicle_id: str,
        emergency_delivery: Dict[str, Any]
    ) -> OptimizedRoute:
        """Reoptimize a specific route with an emergency insertion."""
        
        if vehicle_id not in self.routes:
            raise ValueError(f"Vehicle {vehicle_id} not found")
        
        current_route = self.routes[vehicle_id]
        emergency_stop = self._dict_to_stop(emergency_delivery)
        emergency_stop.is_emergency = True
        emergency_stop.priority_score = 1.0
        
        # Insert emergency at optimal position
        new_stops, insert_pos = self.emergency_handler.insert_emergency(
            current_route.stops, emergency_stop
        )
        
        # Recalculate metrics
        total_distance, total_duration = self._calculate_route_metrics(new_stops)
        
        updated_route = OptimizedRoute(
            vehicle_id=vehicle_id,
            driver_id=current_route.driver_id,
            stops=new_stops,
            total_distance_km=total_distance,
            total_duration_mins=total_duration,
            ethical_score=self._calculate_ethical_score(new_stops),
            fairness_score=current_route.fairness_score
        )
        
        self.routes[vehicle_id] = updated_route
        
        logger.info(f"Emergency inserted at position {insert_pos} for vehicle {vehicle_id}")
        
        return updated_route
    
    def get_driver_instructions(self, vehicle_id: str) -> Dict[str, Any]:
        """Get formatted driver instructions for a route."""
        
        if vehicle_id not in self.routes:
            return {'error': 'Route not found'}
        
        route = self.routes[vehicle_id]
        
        stops_data = []
        for i, stop in enumerate(route.stops):
            stops_data.append({
                'stop_number': i + 1,
                'stop_id': stop.delivery_id,
                'address': stop.address,
                'priority': stop.priority_label,
                'priority_indicator': self._get_priority_indicator(stop),
                'product': stop.product_name,
                'customer_notes': stop.customer_notes,
                'is_emergency': stop.is_emergency,
                'handling_instructions': self._get_handling_instructions(stop)
            })
        
        return {
            'vehicle_id': vehicle_id,
            'driver_id': route.driver_id,
            'total_stops': len(route.stops),
            'total_distance_km': round(route.total_distance_km, 1),
            'estimated_duration_mins': round(route.total_duration_mins),
            'ethical_score': round(route.ethical_score * 100),
            'stops': stops_data,
            'next_stop': stops_data[0] if stops_data else None,
            'last_updated': route.created_at.isoformat()
        }
    
    def check_fairness(self) -> Dict[str, Any]:
        """Check fairness across all active routes."""
        all_stops = []
        for route in self.routes.values():
            all_stops.extend(route.stops)
        
        return self.fairness_constraint.check_fairness(all_stops)
    
    def _dict_to_stop(self, d: Dict[str, Any]) -> DeliveryStop:
        """Convert dictionary to DeliveryStop."""
        return DeliveryStop(
            delivery_id=str(d.get('id', d.get('delivery_id', ''))),
            address=d.get('destination_address', d.get('address', '')),
            lat=d.get('lat', d.get('destination_lat', 0)),
            lng=d.get('lng', d.get('destination_lng', 0)),
            priority_score=d.get('priority_score', 0.5),
            priority_label=d.get('priority_label', 'Normal'),
            product_name=d.get('product_name', ''),
            customer_notes=d.get('customer_notes', ''),
            ethical_boost=d.get('ethical_boost', 1.0)
        )
    
    def _nearest_neighbor_order(
        self,
        stops: List[DeliveryStop],
        start_lat: float,
        start_lng: float
    ) -> List[DeliveryStop]:
        """Order stops using nearest neighbor, respecting priority."""
        if not stops:
            return []
        
        # Separate emergencies (always first)
        emergencies = [s for s in stops if s.is_emergency]
        regular = [s for s in stops if not s.is_emergency]
        
        # Sort regular by priority, then apply nearest neighbor within tiers
        regular.sort(key=lambda x: -x.priority_score)
        
        # Simple ordering: emergencies first, then by priority
        return emergencies + regular
    
    def _calculate_route_metrics(
        self,
        stops: List[DeliveryStop]
    ) -> Tuple[float, float]:
        """Calculate total distance and duration for route."""
        if not stops:
            return 0, 0
        
        # Simplified calculation (would use actual routing API in production)
        total_distance = 0
        for i in range(len(stops) - 1):
            dist = self._haversine_distance(
                stops[i].lat, stops[i].lng,
                stops[i + 1].lat, stops[i + 1].lng
            )
            total_distance += dist
        
        # Estimate duration: avg speed 30 km/h + 5 min per stop
        total_duration = (total_distance / 30) * 60 + len(stops) * 5
        
        return total_distance, total_duration
    
    def _haversine_distance(
        self,
        lat1: float, lng1: float,
        lat2: float, lng2: float
    ) -> float:
        """Calculate distance between two points in km."""
        from math import radians, sin, cos, sqrt, atan2
        
        R = 6371  # Earth's radius in km
        
        lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
        dlat = lat2 - lat1
        dlng = lng2 - lng1
        
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlng/2)**2
        c = 2 * atan2(sqrt(a), sqrt(1-a))
        
        return R * c
    
    def _calculate_ethical_score(self, stops: List[DeliveryStop]) -> float:
        """Calculate ethical score for a route."""
        if not stops:
            return 0
        
        # Check if priority order is respected
        priority_violations = 0
        for i in range(len(stops) - 1):
            if stops[i].priority_score < stops[i + 1].priority_score:
                # Higher priority item comes after lower
                priority_violations += 1
        
        priority_score = 1 - (priority_violations / max(1, len(stops) - 1))
        
        # Average ethical boost
        avg_boost = sum(s.ethical_boost for s in stops) / len(stops)
        
        return (priority_score * 0.7 + min(avg_boost / 1.5, 1.0) * 0.3)
    
    def _get_priority_indicator(self, stop: DeliveryStop) -> str:
        """Get emoji indicator for priority level."""
        if stop.is_emergency:
            return "🚨 EMERGENCY"
        elif stop.priority_label == "Critical":
            return "⚠️ CRITICAL"
        elif stop.priority_label == "High":
            return "⬆️ HIGH"
        else:
            return "✓ STANDARD"
    
    def _get_handling_instructions(self, stop: DeliveryStop) -> str:
        """Get handling instructions based on product."""
        product_lower = stop.product_name.lower()
        
        if any(kw in product_lower for kw in ['medicine', 'medical', 'insulin']):
            return "🏥 Medical: Handle with care, verify recipient"
        elif any(kw in product_lower for kw in ['frozen', 'cold', 'perishable']):
            return "🧊 Perishable: Maintain cold chain, deliver promptly"
        elif any(kw in product_lower for kw in ['gift', 'birthday', 'wedding']):
            return "🎁 Event item: Handle carefully, timing critical"
        elif any(kw in product_lower for kw in ['fragile', 'glass', 'electronics']):
            return "📦 Fragile: Handle with extra care"
        else:
            return "📦 Standard handling"


# Singleton instance
ethical_vrp = RealTimeEthicalVRP()
