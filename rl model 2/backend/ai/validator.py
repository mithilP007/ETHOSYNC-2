from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class ScenarioValidator:
    """
    Validates AI decisions against stress scenarios and edge cases.
    Ensures gracefully handling of surges, conflicts, and vague inputs.
    """
    
    def validate_scenario(self, scenario_name: str, decisions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Runs validation logic for specific stress scenarios.
        """
        validation_results = {
            "scenario": scenario_name,
            "status": "passed",
            "findings": [],
            "safety_triggers": []
        }
        
        if scenario_name == "emergency_surge":
            # Scenario: Multiple critical items at once
            critical_count = len([d for d in decisions if d.get("priority_label") == "Critical"])
            if critical_count > 3:
                validation_results["findings"].append(f"Detected surge: {critical_count} critical items.")
                validation_results["safety_triggers"].append("Triggering multi-partner mobilization.")
        
        elif scenario_name == "conflicting_priorities":
            # Scenario: Medical vs Infrastructure
            has_medical = any("med" in str(d.get("product_name")).lower() for d in decisions)
            has_infra = any("infra" in str(d.get("product_name")).lower() for d in decisions)
            if has_medical and has_infra:
                validation_results["findings"].append("Priority conflict: Medical vs Infrastructure.")
                validation_results["safety_triggers"].append("Applying 'Life Safety First' tie-breaker.")
                
        elif scenario_name == "vague_input":
            # Scenario: Vague product names
            low_conf_items = [d for d in decisions if d.get("confidence_score", 1.0) < 0.7]
            if low_conf_items:
                validation_results["findings"].append(f"Ambiguity detected in {len(low_conf_items)} items.")
                validation_results["safety_triggers"].append("Requesting human clarification.")

        return validation_results

scenario_validator = ScenarioValidator()
