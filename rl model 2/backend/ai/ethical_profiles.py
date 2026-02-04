from typing import Dict, Any

class RegionalEthicalAdapter:
    """
    Adjusts MRS weights based on regional or operational context.
    Allows for cultural and contextual value alignment.
    """
    
    PROFILES = {
        "urban_metro": {
            "human_impact_weight": 0.4,
            "urgency_weight": 0.3,
            "speed_weight": 0.3,
            "label": "Urban Priority: Balanced Efficiency"
        },
        "rural_remote": {
            "human_impact_weight": 0.7,
            "urgency_weight": 0.2,
            "reliability_weight": 0.1,
            "label": "Rural Priority: High Human Impact"
        },
        "disaster_emergency": {
            "human_impact_weight": 0.9,
            "urgency_weight": 0.1,
            "label": "Emergency Priority: Maximal Life Safety"
        }
    }

    def adapt_mrs(self, base_mrs: float, attributes: Dict[str, float], profile_name: str = "urban_metro") -> Dict[str, Any]:
        """
        Applies regional weights to ethical attributes to calculate a contextual MRS.
        """
        profile = self.PROFILES.get(profile_name, self.PROFILES["urban_metro"])
        
        # Simplified adaptation logic: 
        # Shift base MRS based on human_impact_weight of the profile
        impact_w = profile.get("human_impact_weight", 0.5)
        contextual_mrs = base_mrs * (0.8 + 0.4 * impact_w)
        
        return {
            "contextual_mrs": round(min(1.0, contextual_mrs), 3),
            "applied_profile": profile_name,
            "profile_label": profile["label"]
        }

ethical_adapter = RegionalEthicalAdapter()
