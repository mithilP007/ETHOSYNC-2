from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class EthicsEngine:
    """
    Computes the Moral Relevance Score (MRS) for a delivery based on its product type.
    This module is deterministic, explainable, and adjustable.
    """

    # Knowledge base mapping product categories to ethical attributes
    ETHICAL_MAPPING = {
        "medical": {
            "human_impact": 0.95,
            "urgency": 0.9,
            "perishability": 0.8,
            "replaceability": 0.2,
            "category": "Critical"
        },
        "food_emergency": {
            "human_impact": 0.9,
            "urgency": 0.85,
            "perishability": 0.7,
            "replaceability": 0.3,
            "category": "Critical"
        },
        "infrastructure": {
            "human_impact": 0.7,
            "urgency": 0.6,
            "perishability": 0.1,
            "replaceability": 0.5,
            "category": "High"
        },
        "grocery": {
            "human_impact": 0.4,
            "urgency": 0.5,
            "perishability": 0.6,
            "replaceability": 0.8,
            "category": "Normal"
        },
        "ecommerce": {
            "human_impact": 0.2,
            "urgency": 0.3,
            "perishability": 0.0,
            "replaceability": 0.9,
            "category": "Normal"
        }
    }

    def _infer_category(self, product_name: str) -> str:
        """
        Simple keyword-based inference for product category.
        In a production system, this could be an LLM or a more robust classifier.
        """
        name_lower = product_name.lower()
        if any(w in name_lower for w in ["med", "blood", "vaccine", "heart", "oxygen", "insulin", "injection", "first aid"]):
            return "medical"
        if any(w in name_lower for w in ["water", "ration", "aid", "relief", "blanket", "tent"]):
            return "food_emergency"
        if any(w in name_lower for w in ["part", "repair", "grid", "transformer", "cable", "generator", "infrastructure"]):
            return "infrastructure"
        if any(w in name_lower for w in ["milk", "bread", "egg", "fruit", "grocery", "food", "perish"]):
            return "grocery"
        return "ecommerce"

    def compute_mrs(self, product_name: str) -> Dict[str, Any]:
        """
        Computes Moral Relevance Score (MRS) and priority label.
        Formula: MRS = (human_impact * urgency) + perishability - replaceability
        """
        category_key = self._infer_category(product_name)
        attrs = self.ETHICAL_MAPPING.get(category_key, self.ETHICAL_MAPPING["ecommerce"])

        # MRS Formula: Weighted combination of ethical attributes
        # Normalized to roughly [0, 1] range
        raw_mrs = (attrs["human_impact"] * attrs["urgency"]) + (attrs["perishability"] * 0.2) - (attrs["replaceability"] * 0.1)
        mrs_score = max(0.0, min(1.0, raw_mrs))

        # Ethical priority label based on threshold
        if mrs_score > 0.75 or attrs["category"] == "Critical":
            label = "Critical"
        elif mrs_score > 0.45 or attrs["category"] == "High":
            label = "High"
        else:
            label = "Normal"

        explanation = f"Product '{product_name}' identified as {category_key}. " \
                      f"Impact: {attrs['human_impact']}, Urgency: {attrs['urgency']}. " \
                      f"Decision based on human welfare prioritization."

        return {
            "mrs_score": round(mrs_score, 3),
            "priority_label": label,
            "attributes": attrs,
            "explanation": explanation
        }

ethics_engine = EthicsEngine()
