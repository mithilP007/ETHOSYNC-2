"""
Domain-Specific Scoring System for Ω-GELIN
Replaces universal CPS with specialized scoring per delivery domain.
Each domain has its own formula, thresholds, and justification logic.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class DomainScoringEngine:
    """
    Ω-GELIN Deterministic Domain Classification Engine.
    Strictly classifies products into 10 fixed shipping domains.
    """
    
    DOMAINS = {
        "Pharmaceutical & Medical Cargo": ["insulin", "vaccine", "medicine", "blood", "organ", "medical", "surgical", "plasma", "antidote", "bandage", "syringe", "life-support"],
        "Perishable / Reefer Cargo": ["fish", "meat", "dairy", "milk", "fruit", "vegetable", "frozen", "ice cream", "seafood", "flower", "fresh"],
        "Agricultural & Food Grade Cargo": ["grain", "wheat", "corn", "sugar", "rice", "flour", "food", "grocery", "canned", "fertilizer", "seeds"],
        "Hazardous / Dangerous Goods": ["explosives", "flammable", "toxic", "radioactive", "corrosive", "chemical", "acid", "gas", "fuel", "crude oil", "petroleum"],
        "Liquid Bulk / Tanker Cargo": ["oil", "gasoline", "diesel", "wine", "juice", "liquid", "chemical bulk"],
        "Bulk Dry Cargo": ["coal", "iron ore", "bauxite", "sand", "gravel", "cement", "bulk material"],
        "RO-RO (Vehicle & Machinery Cargo)": ["car", "truck", "automobile", "tractor", "machine", "excavator", "vehicle", "bus", "engine", "parts"],
        "Project / Heavy Lift Cargo": ["turbine", "transformer", "boiler", "crane", "oversized", "heavy equipment", "industrial structure"],
        "Military / Government Cargo": ["defense", "ordnance", "military", "relief", "government", "diplomatic", "security"],
        "Containerized General Cargo": [] # Default
    }

    def classify(self, product_name: str) -> Dict[str, Any]:
        """
        Classifies product using keyword detection.
        Returns (Domain, Priority, Confidence).
        """
        name_lower = product_name.lower()
        
        # 1. Pharmaceutical & Medical Cargo (Highest Priority Check)
        if any(kw in name_lower for kw in self.DOMAINS["Pharmaceutical & Medical Cargo"]):
            # Check for life-critical specific items for Critical priority
            critical_medical = ["insulin", "vaccine", "blood", "organ", "antidote", "life-support"]
            if any(kw in name_lower for kw in critical_medical):
                return {
                    "domain": "Pharmaceutical & Medical Cargo",
                    "priority": "Critical",
                    "confidence": 0.98 if any(kw == name_lower for kw in critical_medical) else 0.92
                }
            return {
                "domain": "Pharmaceutical & Medical Cargo",
                "priority": "High", # General medical
                "confidence": 0.88
            }

        # 2. Perishable / Food / Disaster
        if any(kw in name_lower for kw in self.DOMAINS["Perishable / Reefer Cargo"]):
            return {"domain": "Perishable / Reefer Cargo", "priority": "High", "confidence": 0.94}
        
        if any(kw in name_lower for kw in self.DOMAINS["Agricultural & Food Grade Cargo"]):
            # Specific food items are High, fertilizer/seeds are Medium (per rule C)
            if any(kw in name_lower for kw in ["fertilizer", "seeds", "tools", "plow"]):
                return {"domain": "Agricultural & Food Grade Cargo", "priority": "Medium", "confidence": 0.90}
            return {"domain": "Agricultural & Food Grade Cargo", "priority": "High", "confidence": 0.85}

        # 3. Hazardous / Dangerous
        if any(kw in name_lower for kw in self.DOMAINS["Hazardous / Dangerous Goods"]):
            return {"domain": "Hazardous / Dangerous Goods", "priority": "High", "confidence": 0.95}

        # 4. RO-RO / Project / Bulk (Medium Priority)
        if any(kw in name_lower for kw in self.DOMAINS["RO-RO (Vehicle & Machinery Cargo)"]):
            return {"domain": "RO-RO (Vehicle & Machinery Cargo)", "priority": "Medium", "confidence": 0.92}
        
        if any(kw in name_lower for kw in self.DOMAINS["Project / Heavy Lift Cargo"]):
            return {"domain": "Project / Heavy Lift Cargo", "priority": "Medium", "confidence": 0.89}
            
        if any(kw in name_lower for kw in self.DOMAINS["Bulk Dry Cargo"]):
            # Non-urgent bulk is Low (per rule E)
            if any(kw in name_lower for kw in ["sand", "gravel", "cement"]):
                return {"domain": "Bulk Dry Cargo", "priority": "Low", "confidence": 0.85}
            return {"domain": "Bulk Dry Cargo", "priority": "Medium", "confidence": 0.87}

        # 5. Tanker / Liquid
        if any(kw in name_lower for kw in self.DOMAINS["Liquid Bulk / Tanker Cargo"]):
            return {"domain": "Liquid Bulk / Tanker Cargo", "priority": "High", "confidence": 0.91}

        # 6. Military / Government
        if any(kw in name_lower for kw in self.DOMAINS["Military / Government Cargo"]):
            return {"domain": "Military / Government Cargo", "priority": "High", "confidence": 0.90}

        # 7. Standard / Low (General Cargo)
        standard_keywords = ["electronics", "phone", "clothing", "furniture", "lamp", "household", "toy"]
        if any(kw in name_lower for kw in standard_keywords):
            return {"domain": "Containerized General Cargo", "priority": "Standard", "confidence": 0.91}
        
        low_keywords = ["decorative", "promotional", "souvenir", "poster"]
        if any(kw in name_lower for kw in low_keywords):
            return {"domain": "Containerized General Cargo", "priority": "Low", "confidence": 0.88}

        # Default
        return {
            "domain": "Containerized General Cargo",
            "priority": "Standard",
            "confidence": 0.70 # Lower confidence for default
        }

    def compute_all_scores(self, product_data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Compat layer for DecisionPipeline.
        Returns a result matching the expected interface but using new logic.
        """
        product_name = product_data.get("product_name", "General Cargo")
        classification = self.classify(product_name)
        
        # Priority mapping to score for numerical legacy compatibility
        score_map = {"Critical": 1.0, "High": 0.8, "Medium": 0.6, "Standard": 0.4, "Low": 0.2}
        
        return {
            "primary_domain": classification["domain"],
            "primary_score": score_map.get(classification["priority"], 0.4),
            "primary_reasoning": f"Ω-GELIN deterministic classification for {classification['domain']}",
            "urgency_level": classification["priority"].upper(),
            "confidence": classification["confidence"],
            "all_applicable_domains": [classification["domain"]],
            "detailed_scores": []
        }

# Singleton instance
domain_scoring_engine = DomainScoringEngine()
