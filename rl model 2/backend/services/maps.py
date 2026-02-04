import os
import googlemaps
import math
from typing import Dict, Any, List
from services.context_engine import context_engine

class GoogleMapsService:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_MAPS_API_KEY")
        if self.api_key and self.api_key != "MOCK_KEY" and "YOUR_GOOGLE_MAPS" not in self.api_key:
            self.gmaps = googlemaps.Client(key=self.api_key)
        else:
            self.gmaps = None

    async def geocode(self, address: str) -> Dict[str, Any]:
        """Geocodes an address into lat/lng."""
        if not address:
            return {"address": "", "lat": 0, "lng": 0, "source": "empty"}

        # Handle coordinate strings with robust cleaning
        try:
            clean_addr = address.replace(" ", "")
            if "," in clean_addr:
                parts = clean_addr.split(',')
                if len(parts) == 2:
                    lat, lng = map(float, parts)
                    return {"address": address, "lat": lat, "lng": lng, "source": "coordinate_passthrough"}
        except:
            pass

        if not self.gmaps or self.api_key == "YOUR_GOOGLE_MAPS_API_KEY_HERE":
            return {
                "address": address, 
                "lat": 19.0760, # Default to Mumbai coords if totally failed
                "lng": 72.8777, 
                "source": "OMEGA_GELIN_DEFAULT"
            }
        
        try:
            result = self.gmaps.geocode(address)
            if result:
                loc = result[0]['geometry']['location']
                return {
                    "address": result[0]['formatted_address'],
                    "lat": loc['lat'],
                    "lng": loc['lng'],
                    "source": "google_maps_live"
                }
        except Exception:
            pass
            
        return {"address": address, "lat": 19.0760, "lng": 72.8777, "source": "error_fallback"}

    async def reverse_geocode(self, lat: float, lng: float) -> Dict[str, Any]:
        """Converts lat/lng into a formatted address."""
        # Clean fallback address
        fallback_address = f"Location: {lat:.4f}, {lng:.4f}"
        if 18.9 <= lat <= 19.3 and 72.7 <= lng <= 73.0:
            fallback_address = f"Mumbai, Maharashtra ({lat:.4f}, {lng:.4f})"
        elif 18.4 <= lat <= 18.7 and 73.7 <= lng <= 74.0:
            fallback_address = f"Pune, Maharashtra ({lat:.4f}, {lng:.4f})"

        if not self.gmaps or self.api_key == "YOUR_GOOGLE_MAPS_API_KEY_HERE":
            return {
                "address": fallback_address, 
                "lat": lat,
                "lng": lng,
                "source": "OMEGA_GELIN_COORDS"
            }
        
        try:
            result = self.gmaps.reverse_geocode((lat, lng))
            if result:
                return {
                    "address": result[0]['formatted_address'], 
                    "lat": lat,
                    "lng": lng,
                    "source": "google_maps_live"
                }
        except Exception:
            pass
            
        return {
            "address": fallback_address, 
            "lat": lat,
            "lng": lng,
            "source": "error_fallback"
        }

    def _haversine(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculates straight-line distance between two points in km."""
        R = 6371
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        return R * c

    async def get_directions(self, origin: str, destination: str) -> Dict[str, Any]:
        """Gets directions between two points with traffic and coordinate precision."""
        # Detect if coordinates are provided with robust parsing
        has_coords = False
        try:
            o_parts = [p.strip() for p in origin.split(',')]
            d_parts = [p.strip() for p in destination.split(',')]
            if len(o_parts) == 2 and len(d_parts) == 2:
                o_lat, o_lng = map(float, o_parts)
                d_lat, d_lng = map(float, d_parts)
                has_coords = True
        except:
            has_coords = False

        if not self.gmaps:
            if has_coords:
                dist = self._haversine(o_lat, o_lng, d_lat, d_lng)
                
                # If distance is extremely small but not zero, show at least 0.1km
                if 0 < dist < 0.1:
                    dist = 0.1
                
                # Apply 1.3x circuity factor for city roads
                dist_km = dist * 1.3
                
                # Context-aware simulation factors
                weather_risk = context_engine.get_weather_risk(d_lat, d_lng)
                disruption_risk = context_engine.get_disruption_risk(d_lat, d_lng)
                
                # Assume 30km/h average in city traffic
                base_duration = (dist_km / 30) * 60
                
                # Apply risk-based delays
                # Weather risk can add up to 50% delay
                # Disruption risk can add up to 100% delay
                simulated_delay = (weather_risk * 0.5 * base_duration) + (disruption_risk * 1.0 * base_duration)
                duration_mins = max(1, base_duration + simulated_delay)
                
                if dist < 0.001: # Essentially same location
                    dist_km = 0.0
                    duration_mins = 0
                
                return {
                    "polyline": "",
                    "distance_km": round(dist_km, 1),
                    "duration_mins": round(duration_mins, 0),
                    "source": "OMEGA_GELIN_CALCULATED",
                    "warning": "Context-aware simulation active (Traffic/Weather/Disruptions applied)"
                }

            return {
                "polyline": "", 
                "distance_km": 0,
                "duration_mins": 0,
                "source": "api_unavailable",
                "error": "Unable to fetch route"
            }
        
        try:
            # origin and destination can be "lat,lng" strings or addresses
            # Fetch alternative routes to evaluate against real-time conditions
            directions = self.gmaps.directions(
                origin, 
                destination, 
                mode="driving",
                departure_time="now",
                traffic_model="best_guess",
                alternatives=True
            )
            
            if directions:
                scored_routes = []
                
                # Get coords for risk lookup
                # If geocoding was address-based, we extract from the leg
                o_lat = directions[0]['legs'][0]['start_location']['lat']
                o_lng = directions[0]['legs'][0]['start_location']['lng']
                d_lat = directions[0]['legs'][0]['end_location']['lat']
                d_lng = directions[0]['legs'][0]['end_location']['lng']
                
                weather_risk = context_engine.get_weather_risk(d_lat, d_lng)
                disruption_risk = context_engine.get_disruption_risk(d_lat, d_lng)

                for route in directions:
                    leg = route['legs'][0]
                    dist_km = leg['distance']['value'] / 1000
                    
                    # Google provides duration and duration_in_traffic
                    base_duration = leg['duration']['value'] / 60
                    traffic_duration = leg.get('duration_in_traffic', leg['duration'])['value'] / 60
                    traffic_delay = max(0, traffic_duration - base_duration)
                    
                    # Calculate Road Reliability Score
                    # RouteScore = (Travel_Time * 0.4) + (Traffic_Delay * 0.3) + (Weather_Risk * 0.2) + (Disruption_Risk * 0.1)
                    score = context_engine.calculate_route_score(
                        travel_time=traffic_duration,
                        traffic_delay=traffic_delay,
                        weather_risk=weather_risk,
                        disruption_risk=disruption_risk
                    )
                    
                    # Discard blocked routes (Risk > 0.9 is considered invalid in this simulation)
                    if disruption_risk < 0.9:
                        scored_routes.append({
                            "route": route,
                            "score": score,
                            "dist_km": dist_km,
                            "duration_mins": traffic_duration
                        })
                
                if not scored_routes:
                    # Fallback to safest if all blocked (per requirements)
                    best_option = {
                        "route": directions[0],
                        "dist_km": directions[0]['legs'][0]['distance']['value'] / 1000,
                        "duration_mins": directions[0]['legs'][0].get('duration_in_traffic', directions[0]['legs'][0]['duration'])['value'] / 60
                    }
                else:
                    # Select lowest score route
                    best_option = min(scored_routes, key=lambda x: x['score'])
                
                selected_route = best_option['route']
                
                return {
                    "polyline": selected_route['overview_polyline']['points'],
                    "distance_km": round(best_option['dist_km'], 1),
                    "duration_mins": round(best_option['duration_mins'], 0),
                    "source": "google_maps_live_context_aware"
                }
        except Exception as e:
            if has_coords:
                dist = self._haversine(o_lat, o_lng, d_lat, d_lng)
                dist_km = dist * 1.3
                duration_mins = max(1, (dist_km / 30) * 60)
                return {
                    "polyline": "",
                    "distance_km": round(dist_km, 1),
                    "duration_mins": round(duration_mins, 0),
                    "source": "OMEGA_GELIN_CALCULATED",
                    "warning": "Safe-mode fallback distance calculation"
                }
            pass
            
        return {
            "distance_km": 0, 
            "duration_mins": 0, 
            "source": "error_fallback",
            "error": "Unable to fetch route"
        }

maps_service = GoogleMapsService()
