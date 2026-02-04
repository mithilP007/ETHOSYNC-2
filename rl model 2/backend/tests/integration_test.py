import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from api.endpoints import detect_region
from ai.capacity_optimizer import capacity_optimizer

def test_region_detection():
    # Mumbai coordinates
    assert detect_region(19.0760, 72.8777) == "urban_metro"
    # Rural coordinates
    assert detect_region(12.0, 70.0) == "rural_remote"
    print("[PASS] Region detection logic verified.")

def test_capacity_optimization():
    opt = capacity_optimizer.optimize()
    assert "demand_prediction" in opt
    assert "current_resources" in opt
    assert "recommendation" in opt
    print(f"[PASS] Capacity optimization cycle verified. Recommends: {opt['recommendation']['recommended_action']}")

if __name__ == "__main__":
    print("Running integration tests...")
    test_region_detection()
    test_capacity_optimization()
    print("All integration tests passed.")
