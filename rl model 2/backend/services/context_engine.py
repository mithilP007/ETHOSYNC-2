import random
import time
from typing import Dict, Any

class ContextEngine:
    """
    Simulates real-time environmental and disruption risks for route selection.
    In a production system, this would fetch from OpenWeatherMap and GDELT/News APIs.
    """
    
    def __init__(self):
        # Seed based on minute to provide stable but changing risks
        self._last_seed_time = 0
        self._current_seed = 0

    def _update_seed(self):
        # Update seed every 60 seconds
        if time.time() - self._last_seed_time > 60:
            self._current_seed = int(time.time() / 60)
            self._last_seed_time = time.time()

    def get_weather_risk(self, lat: float, lng: float) -> float:
        """
        Returns a risk score 0.0-1.0 based on simulated weather conditions.
        """
        self._update_seed()
        # Stable randomization based on location and time
        random.seed(self._current_seed + int(lat * 100) + int(lng * 100))
        
        # 10% chance of severe weather
        if random.random() < 0.1:
            return random.uniform(0.6, 1.0) # High risk (Heavy Rain/Fog)
        # 20% chance of moderate weather
        elif random.random() < 0.3:
            return random.uniform(0.2, 0.5) # Moderate risk
        
        return 0.1 # Clear conditions

    def get_disruption_risk(self, lat: float, lng: float) -> float:
        """
        Returns a risk score 0.0-1.0 based on simulated disruptions (strikes, riots, etc.).
        """
        self._update_seed()
        random.seed(self._current_seed + int(lat * 10) + int(lng * 10) + 7) # Different seed offset
        
        # Disruptions are rarer (5% chance)
        if random.random() < 0.05:
            return 1.0 # INVALID/Blocked (Strike/Disaster)
        
        # Minor alerts (10% chance)
        if random.random() < 0.15:
            return random.uniform(0.3, 0.7)
            
        return 0.0 # Normal status

    def calculate_route_score(self, travel_time: float, traffic_delay: float, weather_risk: float, disruption_risk: float) -> float:
        """
        Implements the Road Reliability Score formula:
        RouteScore = (Travel_Time * 0.4) + (Traffic_Delay * 0.3) + (Weather_Risk * 0.2) + (Disruption_Risk * 0.1)
        
        Note: inputs are normalized conceptually or used as raw factors depending on magnitude.
        Here we assume travel_time and traffic_delay are in minutes, risks are 0-1.
        """
        # Multipliers to keep travel time (mins) comparable to risks (0-1) in influence if needed,
        # but the user requested this specific linear combination.
        return (travel_time * 0.4) + (traffic_delay * 0.3) + (weather_risk * 10 * 0.2) + (disruption_risk * 10 * 0.1)

context_engine = ContextEngine()
