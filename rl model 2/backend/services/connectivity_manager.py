"""
Graceful Degradation System for Ω-GELIN
Implements three operational modes based on connectivity status.

ONLINE MODE: Full optimization + live traffic
LIMITED_CONNECTIVITY MODE: Cached maps + rule-based priority
OFFLINE MODE: Ethical rules only + static routing

The system NEVER fails silently.
"""

from enum import Enum
from typing import Dict, Any, Optional
from dataclasses import dataclass
import logging
import asyncio
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class OperationalMode(Enum):
    """System operational modes."""
    ONLINE = "online"
    LIMITED_CONNECTIVITY = "limited_connectivity"
    OFFLINE = "offline"


@dataclass
class SystemStatus:
    """Current system operational status."""
    mode: OperationalMode
    google_maps_available: bool
    rl_optimizer_available: bool
    last_connectivity_check: datetime
    degraded_components: list
    message: str


class ConnectivityManager:
    """
    Manages system connectivity and graceful degradation.
    Ensures the system always operates at the best possible level.
    """
    
    # Connectivity check settings
    CHECK_INTERVAL_SECONDS = 30
    TIMEOUT_SECONDS = 5
    
    # Cached data for offline mode
    _cached_routes: Dict[str, Any] = {}
    _cached_distances: Dict[str, float] = {}
    
    def __init__(self):
        self._current_mode = OperationalMode.ONLINE
        self._last_check = datetime.utcnow()
        self._google_maps_status = True
        self._rl_status = True
        self._degraded_components = []
        logger.info("ConnectivityManager initialized in ONLINE mode")
    
    async def check_connectivity(self) -> SystemStatus:
        """
        Check all external service connectivity.
        Updates internal state and returns current status.
        """
        degraded = []
        
        # Check Google Maps API
        google_maps_ok = await self._check_google_maps()
        if not google_maps_ok:
            degraded.append("google_maps")
        
        # Check RL optimizer (simulated - in production, would check model server)
        rl_ok = await self._check_rl_optimizer()
        if not rl_ok:
            degraded.append("rl_optimizer")
        
        # Determine operational mode
        if not degraded:
            mode = OperationalMode.ONLINE
            message = "All systems operational. Full optimization enabled."
        elif "google_maps" not in degraded:
            mode = OperationalMode.LIMITED_CONNECTIVITY
            message = f"Degraded: {', '.join(degraded)}. Using rule-based fallbacks."
        else:
            mode = OperationalMode.OFFLINE
            message = "Offline mode active. Using cached data and ethical rules only."
        
        self._current_mode = mode
        self._last_check = datetime.utcnow()
        self._google_maps_status = google_maps_ok
        self._rl_status = rl_ok
        self._degraded_components = degraded
        
        logger.info(f"Connectivity check: {mode.value} - {message}")
        
        return SystemStatus(
            mode=mode,
            google_maps_available=google_maps_ok,
            rl_optimizer_available=rl_ok,
            last_connectivity_check=self._last_check,
            degraded_components=degraded,
            message=message
        )
    
    async def _check_google_maps(self) -> bool:
        """Check Google Maps API availability."""
        try:
            # In production: Make a lightweight API call
            # For now, check if API key is configured
            import os
            api_key = os.getenv("GOOGLE_MAPS_API_KEY", "")
            if not api_key or api_key == "MOCK_KEY":
                logger.warning("Google Maps API key not configured")
                return False
            return True
        except Exception as e:
            logger.error(f"Google Maps check failed: {e}")
            return False
    
    async def _check_rl_optimizer(self) -> bool:
        """Check RL optimizer availability."""
        try:
            # RL is always available locally (no external dependency)
            return True
        except Exception as e:
            logger.error(f"RL optimizer check failed: {e}")
            return False
    
    def get_current_mode(self) -> OperationalMode:
        """Get current operational mode without re-checking."""
        return self._current_mode
    
    def get_status(self) -> SystemStatus:
        """Get current status without re-checking."""
        return SystemStatus(
            mode=self._current_mode,
            google_maps_available=self._google_maps_status,
            rl_optimizer_available=self._rl_status,
            last_connectivity_check=self._last_check,
            degraded_components=self._degraded_components,
            message=self._get_mode_message()
        )
    
    def _get_mode_message(self) -> str:
        """Get human-readable message for current mode."""
        if self._current_mode == OperationalMode.ONLINE:
            return "All systems operational. Full optimization enabled."
        elif self._current_mode == OperationalMode.LIMITED_CONNECTIVITY:
            return f"Limited mode: {', '.join(self._degraded_components)} unavailable."
        else:
            return "Offline mode: Using cached data and ethical rules only."
    
    # ========== MODE-SPECIFIC BEHAVIORS ==========
    
    def should_use_live_traffic(self) -> bool:
        """Check if live traffic data should be used."""
        return self._current_mode == OperationalMode.ONLINE
    
    def should_use_rl_optimization(self) -> bool:
        """Check if RL optimization should be used."""
        return self._current_mode in [OperationalMode.ONLINE, OperationalMode.LIMITED_CONNECTIVITY]
    
    def should_cache_result(self) -> bool:
        """Check if results should be cached (for offline fallback)."""
        return True  # Always cache for resilience
    
    def get_fallback_distance(self, origin: str, destination: str) -> Optional[float]:
        """Get cached distance for offline mode."""
        key = f"{origin}|{destination}"
        return self._cached_distances.get(key)
    
    def cache_distance(self, origin: str, destination: str, distance_km: float):
        """Cache distance for future offline use."""
        key = f"{origin}|{destination}"
        self._cached_distances[key] = distance_km
        # Also cache reverse
        reverse_key = f"{destination}|{origin}"
        self._cached_distances[reverse_key] = distance_km
    
    def get_fallback_route(self, origin: str, destination: str) -> Optional[Dict[str, Any]]:
        """Get cached route for offline mode."""
        key = f"{origin}|{destination}"
        return self._cached_routes.get(key)
    
    def cache_route(self, origin: str, destination: str, route_data: Dict[str, Any]):
        """Cache route for future offline use."""
        key = f"{origin}|{destination}"
        self._cached_routes[key] = route_data


class GracefulDegradationHandler:
    """
    Handles graceful degradation of system components.
    Ensures core ethical functionality is always available.
    """
    
    def __init__(self, connectivity_manager: ConnectivityManager):
        self.connectivity = connectivity_manager
    
    async def get_route_with_fallback(
        self, 
        origin: str, 
        destination: str, 
        maps_service
    ) -> Dict[str, Any]:
        """
        Get route with graceful fallback.
        """
        mode = self.connectivity.get_current_mode()
        
        if mode == OperationalMode.ONLINE:
            # Full Google Maps integration
            try:
                route = await maps_service.get_directions(origin, destination)
                self.connectivity.cache_route(origin, destination, route)
                return {**route, "source": "google_maps_live"}
            except Exception as e:
                logger.error(f"Live route failed, falling back: {e}")
                # Fall through to cached
        
        if mode in [OperationalMode.LIMITED_CONNECTIVITY, OperationalMode.OFFLINE]:
            # Try cached route
            cached = self.connectivity.get_fallback_route(origin, destination)
            if cached:
                return {**cached, "source": "cached", "warning": "Using cached route data"}
        
        # Ultimate fallback: Estimate
        estimated_distance = self._estimate_distance(origin, destination)
        return {
            "polyline": "",
            "distance_km": estimated_distance,
            "duration_mins": estimated_distance * 2,  # Rough estimate: 30km/h avg
            "source": "estimated",
            "warning": "Route data unavailable. Using estimated values."
        }
    
    def _estimate_distance(self, origin: str, destination: str) -> float:
        """Estimate distance when no data available."""
        # Check cache first
        cached = self.connectivity.get_fallback_distance(origin, destination)
        if cached:
            return cached
        # Default estimate (10km for local deliveries)
        return 10.0
    
    async def optimize_deliveries_with_fallback(
        self,
        deliveries: list,
        partners: list,
        rl_optimizer,
        warehouse: Dict[str, Any] = None
    ) -> list:
        """
        Optimize deliveries with graceful fallback.
        """
        mode = self.connectivity.get_current_mode()
        
        if self.connectivity.should_use_rl_optimization():
            # Use RL optimizer
            try:
                return await rl_optimizer.optimize_logistics(deliveries, partners, warehouse)
            except Exception as e:
                logger.error(f"RL optimization failed: {e}")
        
        # Fallback: Simple priority-based assignment
        return self._rule_based_assignment(deliveries, partners)
    
    def _rule_based_assignment(
        self, 
        deliveries: list, 
        partners: list
    ) -> list:
        """
        Simple rule-based assignment when RL is unavailable.
        Respects ethical hierarchy without optimization.
        """
        # Sort by priority score
        sorted_deliveries = sorted(
            deliveries, 
            key=lambda x: x.get("priority_score", 0), 
            reverse=True
        )
        
        results = []
        delivery_idx = 0
        
        for partner in partners:
            capacity = partner.get("capacity", 5)
            assigned = sorted_deliveries[delivery_idx:delivery_idx + capacity]
            delivery_idx += capacity
            
            if assigned:
                results.append({
                    "partner_id": partner["id"],
                    "partner_name": partner["name"],
                    "deliveries": assigned,
                    "route": {"points": "", "distance_km": 0, "duration_mins": 0},
                    "ethical_reasoning": "Rule-based assignment (degraded mode). Priority order preserved.",
                    "ai_confidence": 0.7,  # Lower confidence in degraded mode
                    "degraded_mode": True
                })
        
        return results


# Singleton instances
connectivity_manager = ConnectivityManager()
degradation_handler = GracefulDegradationHandler(connectivity_manager)
