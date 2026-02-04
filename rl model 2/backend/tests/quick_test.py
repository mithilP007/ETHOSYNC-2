"""Quick validation test for core Omega-GELIN components."""
import sys
sys.path.insert(0, '.')
import asyncio

from ai.domain_scoring import domain_scoring_engine
from ai.ethical_hierarchy import ethical_arbitrator
from ai.decision_pipeline import decision_pipeline

def test_domain_scoring():
    result = domain_scoring_engine.compute_all_scores({'product_name': 'Insulin Injection'})
    assert result["primary_domain"] == "medical", f"Expected medical, got {result['primary_domain']}"
    assert result["primary_score"] > 0.7, f"Score too low: {result['primary_score']}"
    print(f"[PASS] Domain Scoring: {result['primary_domain']} = {result['primary_score']:.3f}")

def test_hierarchy():
    deliveries = [
        {'product_name': 'Blood', 'domain': 'medical', 'score': 0.9, 'urgency_level': 'CRITICAL'},
        {'product_name': 'Phone', 'domain': 'convenience', 'score': 0.3, 'urgency_level': 'NORMAL'}
    ]
    arb = ethical_arbitrator.arbitrate_conflict(deliveries)
    assert arb["winner"]["product_name"] == "Blood", "Medical should win over convenience"
    print(f"[PASS] Hierarchy: Medical wins over convenience")

async def test_pipeline():
    r = await decision_pipeline.process('Emergency Blood', 'Hospital')
    assert r.priority_score >= 0.9, f"Emergency score too low: {r.priority_score}"
    print(f"[PASS] Pipeline: {r.priority_label}, Score: {r.priority_score:.3f}")
    print(f"       Outcome: {r.outcome.value}, Domain: {r.domain}")

if __name__ == "__main__":
    print("=" * 50)
    print("OMEGA-GELIN QUICK VALIDATION")
    print("=" * 50)
    
    try:
        test_domain_scoring()
        test_hierarchy()
        asyncio.run(test_pipeline())
        print("=" * 50)
        print("ALL CORE TESTS PASSED")
        print("=" * 50)
    except Exception as e:
        print(f"[FAIL] {e}")
        import traceback
        traceback.print_exc()
