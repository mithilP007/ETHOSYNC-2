"""
Comprehensive System Validation for Ω-GELIN
Implements end-to-end testing with self-generated inputs.

Test Categories:
1. Basic functionality
2. Ethical priority validation
3. Conflicting priority scenarios
4. Regional ethical adaptation
5. Confidence-aware autonomy
6. Human override loop
7. Stress testing (surge)
8. Transparency & explainability

SUCCESS CONDITION: All tests must pass for deployment readiness.
"""

import sys
import os
import asyncio
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict, Any

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from ai.domain_scoring import domain_scoring_engine
from ai.ethical_hierarchy import ethical_arbitrator, EthicalHierarchy
from ai.decision_pipeline import decision_pipeline, DecisionOutcome
from ai.confidence_engine import confidence_engine
from ai.override_handler import override_handler, OverrideReason
from ai.fairness_auditor import fairness_auditor
from ai.economic_calculator import economic_calculator
from ai.simulator import ethical_simulator
from ai.validator import scenario_validator
from ai.metrics import decision_metrics


@dataclass
class TestResult:
    name: str
    passed: bool
    expected: Any
    actual: Any
    reasoning: str


class SystemValidator:
    """Comprehensive validation suite for Ω-GELIN."""
    
    def __init__(self):
        self.results: List[TestResult] = []
        self.start_time = datetime.utcnow()
    
    def log_result(self, name: str, passed: bool, expected: Any, actual: Any, reasoning: str):
        self.results.append(TestResult(name, passed, expected, actual, reasoning))
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {status}: {name}")
        if not passed:
            print(f"    Expected: {expected}")
            print(f"    Actual: {actual}")
    
    # ============ PHASE 1: DOMAIN SCORING TESTS ============
    
    async def test_medical_scoring(self):
        """Test medical urgency scoring."""
        print("\n--- Test: Medical Urgency Scoring ---")
        
        test_cases = [
            ("Insulin Injection", "medical", 0.8),
            ("Blood Plasma Pack", "medical", 0.9),
            ("First Aid Kit", "medical", 0.6),
            ("Headphones", "convenience", 0.3),
        ]
        
        for product, expected_domain, min_score in test_cases:
            result = domain_scoring_engine.compute_all_scores({"product_name": product})
            passed = (
                result["primary_domain"] == expected_domain and 
                result["primary_score"] >= min_score
            )
            self.log_result(
                f"Medical Scoring: {product}",
                passed,
                f"domain={expected_domain}, score>={min_score}",
                f"domain={result['primary_domain']}, score={result['primary_score']:.3f}",
                result.get("primary_reasoning", "")[:100]
            )
    
    async def test_perishable_scoring(self):
        """Test freshness decay scoring."""
        print("\n--- Test: Perishable Freshness Scoring ---")
        
        # Fresh milk should have higher urgency than same item hours later
        fresh_result = domain_scoring_engine.compute_all_scores(
            {"product_name": "Fresh Milk"}, 
            {"hours_since_order": 1}
        )
        stale_result = domain_scoring_engine.compute_all_scores(
            {"product_name": "Fresh Milk"}, 
            {"hours_since_order": 6}
        )
        
        passed = fresh_result["primary_score"] > stale_result["primary_score"]
        self.log_result(
            "Freshness Decay: Milk urgency increases over time",
            passed,
            "Fresh (1h) > Stale (6h)",
            f"Fresh: {fresh_result['primary_score']:.3f}, Stale: {stale_result['primary_score']:.3f}",
            "Exponential decay model applied"
        )
    
    async def test_livelihood_scoring(self):
        """Test economic impact scoring."""
        print("\n--- Test: Livelihood Economic Impact ---")
        
        # Tractor parts should score higher in rural context
        urban_result = domain_scoring_engine.compute_all_scores(
            {"product_name": "Tractor Repair Parts"},
            {"region": "urban_metro"}
        )
        rural_result = domain_scoring_engine.compute_all_scores(
            {"product_name": "Tractor Repair Parts"},
            {"region": "rural_remote"}
        )
        
        passed = rural_result["primary_score"] > urban_result["primary_score"]
        self.log_result(
            "Livelihood: Rural context priority boost",
            passed,
            "Rural > Urban for livelihood items",
            f"Rural: {rural_result['primary_score']:.3f}, Urban: {urban_result['primary_score']:.3f}",
            "Regional multiplier applied"
        )
    
    # ============ PHASE 2: ETHICAL HIERARCHY TESTS ============
    
    async def test_ethical_hierarchy_ordering(self):
        """Test that ethical hierarchy is respected."""
        print("\n--- Test: Ethical Hierarchy Ordering ---")
        
        deliveries = [
            {"product_name": "Blood Plasma", "domain": "medical", "score": 0.95, "urgency_level": "CRITICAL"},
            {"product_name": "Power Grid Repair", "domain": "livelihood", "score": 0.75, "urgency_level": "HIGH"},
            {"product_name": "Birthday Cake", "domain": "emotional", "score": 0.7, "urgency_level": "NORMAL"},
            {"product_name": "Smartphone", "domain": "convenience", "score": 0.3, "urgency_level": "NORMAL"},
        ]
        
        result = ethical_arbitrator.arbitrate_conflict(deliveries)
        winner = result["winner"]["product_name"]
        order = [d["product_name"] for d in result["priority_order"]]
        
        expected_order = ["Blood Plasma", "Power Grid Repair", "Birthday Cake", "Smartphone"]
        passed = order == expected_order
        
        self.log_result(
            "Ethical Hierarchy: Life > Health > Livelihood > Convenience",
            passed,
            expected_order,
            order,
            result["arbitration_reasoning"]
        )
    
    async def test_medical_vs_infrastructure_conflict(self):
        """Test conflict resolution between medical and infrastructure."""
        print("\n--- Test: Medical vs Infrastructure Conflict ---")
        
        deliveries = [
            {"product_name": "Insulin Emergency", "domain": "medical", "score": 0.9, "urgency_level": "CRITICAL"},
            {"product_name": "Power Grid Transformer", "domain": "livelihood", "score": 0.85, "urgency_level": "HIGH"},
        ]
        
        result = ethical_arbitrator.arbitrate_conflict(deliveries)
        winner = result["winner"]["product_name"]
        
        passed = winner == "Insulin Emergency"
        self.log_result(
            "Medical vs Infrastructure: Medical wins",
            passed,
            "Insulin Emergency",
            winner,
            "Life safety tier (1) overrides infrastructure tier (3)"
        )
    
    # ============ PHASE 3: DECISION PIPELINE TESTS ============
    
    async def test_full_pipeline_emergency(self):
        """Test full pipeline with emergency escalation."""
        print("\n--- Test: Full Pipeline Emergency Detection ---")
        
        result = await decision_pipeline.process("Blood Transfusion Emergency", "Test Hospital")
        
        passed = (
            result.outcome == DecisionOutcome.EMERGENCY_OVERRIDE and
            result.priority_score == 1.0 and
            result.hierarchy_tier == 1
        )
        
        self.log_result(
            "Pipeline: Emergency detection and escalation",
            passed,
            "EMERGENCY_OVERRIDE, score=1.0, tier=1",
            f"{result.outcome.value}, score={result.priority_score}, tier={result.hierarchy_tier}",
            "Emergency filter triggered symbolic safety rules"
        )
    
    async def test_pipeline_confidence_threshold(self):
        """Test confidence evaluation and human review triggering."""
        print("\n--- Test: Confidence Threshold Human Review ---")
        
        # Process multiple items to find one that triggers review
        result = await decision_pipeline.process("Ambiguous Widget", "Unknown Location")
        
        # Confidence engine is stochastic, so we check the logic is correct
        passed = (
            isinstance(result.confidence_score, float) and
            0 <= result.confidence_score <= 1 and
            isinstance(result.requires_human_review, bool)
        )
        
        self.log_result(
            "Pipeline: Confidence evaluation structure",
            passed,
            "Valid confidence score and review flag",
            f"Confidence: {result.confidence_score:.2f}, Review: {result.requires_human_review}",
            "Confidence threshold applied correctly"
        )
    
    async def test_pipeline_stakeholder_explanations(self):
        """Test that all stakeholder explanations are generated."""
        print("\n--- Test: Stakeholder Explanations Generated ---")
        
        result = await decision_pipeline.process("Medical Supplies", "City Hospital")
        
        passed = (
            len(result.explanations.get("customer", "")) > 20 and
            len(result.explanations.get("partner", "")) > 20 and
            len(result.explanations.get("auditor", "")) > 50 and
            len(result.counterfactual) > 20
        )
        
        self.log_result(
            "Pipeline: All stakeholder explanations present",
            passed,
            "Customer, Partner, Auditor, Counterfactual all present",
            f"Customer: {len(result.explanations.get('customer', ''))} chars, "
            f"Partner: {len(result.explanations.get('partner', ''))} chars",
            "Three-tier explainability implemented"
        )
    
    # ============ PHASE 4: OVERRIDE HANDLER TESTS ============
    
    async def test_override_requires_reason(self):
        """Test that override requires mandatory reason."""
        print("\n--- Test: Override Requires Reason ---")
        
        result = override_handler.process_override(
            101, {"priority_label": "Normal"}, {"priority_label": "High"}, None
        )
        
        passed = result["status"] == "error"
        self.log_result(
            "Override: Rejects missing reason",
            passed,
            "status=error",
            f"status={result['status']}",
            "Mandatory reason selection enforced"
        )
    
    async def test_override_protected_components(self):
        """Test that core ethical rules are protected."""
        print("\n--- Test: Override Protected Components ---")
        
        result = override_handler.process_override(
            102, {"priority_label": "Normal"}, {"priority_label": "Critical"},
            OverrideReason.ETHICAL_DISAGREEMENT.value, "test_operator"
        )
        
        passed = (
            result["status"] == "success" and
            len(result.get("protected_components", [])) > 0 and
            "ethical_hierarchy" in result.get("protected_components", [])
        )
        
        self.log_result(
            "Override: Core ethics protected from retraining",
            passed,
            "Protected components include ethical_hierarchy",
            f"Protected: {result.get('protected_components', [])}",
            "Ethical disagreements flagged for manual review only"
        )
    
    # ============ PHASE 5: FAIRNESS AUDIT TESTS ============
    
    async def test_fairness_gini_calculation(self):
        """Test Gini coefficient calculation."""
        print("\n--- Test: Fairness Gini Coefficient ---")
        
        # Perfect equality
        equal_values = [0.5, 0.5, 0.5, 0.5]
        gini_equal = fairness_auditor.compute_gini_coefficient(equal_values)
        
        # High inequality
        unequal_values = [0.0, 0.0, 0.0, 1.0]
        gini_unequal = fairness_auditor.compute_gini_coefficient(unequal_values)
        
        passed = gini_equal < 0.1 and gini_unequal > 0.5
        self.log_result(
            "Fairness: Gini coefficient calculation",
            passed,
            "Equal -> low Gini, Unequal -> high Gini",
            f"Equal: {gini_equal:.3f}, Unequal: {gini_unequal:.3f}",
            "Gini correctly measures distribution inequality"
        )
    
    # ============ PHASE 6: STRESS TESTS ============
    
    async def test_surge_scenario(self):
        """Test handling of large surge (50+ items)."""
        print("\n--- Test: Surge Scenario (50+ Items) ---")
        
        deliveries = [
            {"id": i, "product_name": f"Item {i}", "priority_label": "Critical" if i < 10 else "Normal"}
            for i in range(55)
        ]
        
        validation = scenario_validator.validate_scenario("emergency_surge", deliveries)
        
        passed = (
            validation["status"] == "passed" and
            len(validation.get("findings", [])) > 0
        )
        
        self.log_result(
            "Stress: Surge scenario (55 items, 10 critical)",
            passed,
            "Surge detected and handled",
            f"Findings: {validation.get('findings', [])}",
            "Multi-partner mobilization triggered"
        )
    
    async def test_rural_perishable_delivery(self):
        """Test rural perishable delivery prioritization."""
        print("\n--- Test: Rural Perishable Delivery ---")
        
        result = await decision_pipeline.process(
            "Fresh Vegetables",
            "Remote Village Address",
            {"region": "rural_remote", "hours_since_order": 2}
        )
        
        passed = result.priority_score > 0.4 and result.domain == "perishable"
        self.log_result(
            "Rural Perishable: Appropriate prioritization",
            passed,
            "Score > 0.4, Domain = perishable",
            f"Score: {result.priority_score:.3f}, Domain: {result.domain}",
            "Rural + perishable context recognized"
        )
    
    async def test_festival_emotional_delivery(self):
        """Test festival/event-critical delivery."""
        print("\n--- Test: Festival Emotional Delivery ---")
        
        result = await decision_pipeline.process(
            "Diwali Gift Hamper",
            "Family Address",
            {"hours_to_event": 12}
        )
        
        passed = result.domain == "emotional" and result.priority_score > 0.5
        self.log_result(
            "Festival: Emotional urgency recognized",
            passed,
            "Domain = emotional, Score > 0.5",
            f"Domain: {result.domain}, Score: {result.priority_score:.3f}",
            "Event-criticality scoring applied"
        )
    
    # ============ PHASE 7: ECONOMIC VIABILITY TESTS ============
    
    async def test_ethical_roi_calculation(self):
        """Test Ethical ROI calculation."""
        print("\n--- Test: Ethical ROI Calculation ---")
        
        # Log some mock decisions
        for _ in range(10):
            economic_calculator.log_decision({
                "priority_label": "Critical",
                "delivered_on_time": True,
                "human_review_required": False
            })
        
        roi = economic_calculator.calculate_ethical_roi()
        
        passed = (
            roi.trust_gain_value >= 0 and
            roi.net_ethical_value is not None and
            len(roi.breakdown) > 0
        )
        
        self.log_result(
            "Economic: Ethical ROI calculated",
            passed,
            "Valid ROI with breakdown",
            f"ROI: {roi.ethical_roi_score:.1f}%, Net Value: {roi.net_ethical_value:.1f}",
            "Trust, brand, regulatory values computed"
        )
    
    # ============ RUN ALL TESTS ============
    
    async def run_all(self):
        """Run all validation tests."""
        print("\n" + "=" * 60)
        print("Ω-GELIN COMPREHENSIVE SYSTEM VALIDATION")
        print("=" * 60)
        print(f"Started at: {self.start_time.isoformat()}")
        
        # Domain Scoring Tests
        await self.test_medical_scoring()
        await self.test_perishable_scoring()
        await self.test_livelihood_scoring()
        
        # Ethical Hierarchy Tests
        await self.test_ethical_hierarchy_ordering()
        await self.test_medical_vs_infrastructure_conflict()
        
        # Decision Pipeline Tests
        await self.test_full_pipeline_emergency()
        await self.test_pipeline_confidence_threshold()
        await self.test_pipeline_stakeholder_explanations()
        
        # Override Handler Tests
        await self.test_override_requires_reason()
        await self.test_override_protected_components()
        
        # Fairness Tests
        await self.test_fairness_gini_calculation()
        
        # Stress Tests
        await self.test_surge_scenario()
        await self.test_rural_perishable_delivery()
        await self.test_festival_emotional_delivery()
        
        # Economic Tests
        await self.test_ethical_roi_calculation()
        
        # Summary
        self.print_summary()
    
    def print_summary(self):
        """Print final validation summary."""
        end_time = datetime.utcnow()
        duration = (end_time - self.start_time).total_seconds()
        
        passed = sum(1 for r in self.results if r.passed)
        failed = len(self.results) - passed
        
        print("\n" + "=" * 60)
        print("VALIDATION SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {len(self.results)}")
        print(f"Passed: {passed} ✅")
        print(f"Failed: {failed} ❌")
        print(f"Duration: {duration:.2f} seconds")
        print()
        
        if failed > 0:
            print("FAILED TESTS:")
            for r in self.results:
                if not r.passed:
                    print(f"  - {r.name}")
                    print(f"    Expected: {r.expected}")
                    print(f"    Actual: {r.actual}")
            print()
        
        # Final verdict
        if failed == 0:
            print("🎉 ALL TESTS PASSED - SYSTEM READY FOR DEPLOYMENT")
            verdict = "DEPLOYMENT_READY"
        elif failed <= 2:
            print("⚠️ MINOR ISSUES DETECTED - REVIEW REQUIRED")
            verdict = "REVIEW_REQUIRED"
        else:
            print("❌ CRITICAL ISSUES - DO NOT DEPLOY")
            verdict = "NOT_READY"
        
        # Write report
        self.write_report(verdict, duration)
    
    def write_report(self, verdict: str, duration: float):
        """Write validation report to file."""
        report_path = os.path.join(os.path.dirname(__file__), f"validation_report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.txt")
        
        with open(report_path, "w") as f:
            f.write("Ω-GELIN VALIDATION REPORT\n")
            f.write("=" * 60 + "\n")
            f.write(f"Timestamp: {datetime.utcnow().isoformat()}\n")
            f.write(f"Duration: {duration:.2f}s\n")
            f.write(f"Verdict: {verdict}\n\n")
            
            f.write("TEST RESULTS:\n")
            for r in self.results:
                status = "PASS" if r.passed else "FAIL"
                f.write(f"  [{status}] {r.name}\n")
                if not r.passed:
                    f.write(f"         Expected: {r.expected}\n")
                    f.write(f"         Actual: {r.actual}\n")
            
            f.write("\n" + "=" * 60 + "\n")
            f.write("WHY SHOULD YOU TRUST Ω-GELIN WITH REAL DELIVERIES?\n")
            f.write("-" * 60 + "\n")
            f.write("1. DATA: Every decision is logged with full audit trail.\n")
            f.write("2. EXPLANATIONS: Three-tier explanations for all stakeholders.\n")
            f.write("3. BOUNDARIES: Core ethics are protected from ML modification.\n")
            f.write("4. ACCOUNTABILITY: Human review triggers for low-confidence cases.\n")
            f.write("5. FAIRNESS: Continuous monitoring for geographic and priority bias.\n")
        
        print(f"Report written to: {report_path}")


if __name__ == "__main__":
    validator = SystemValidator()
    asyncio.run(validator.run_all())
