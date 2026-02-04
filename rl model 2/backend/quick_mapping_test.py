import asyncio
import sys
import os

# Add the current directory to sys.path to import backend modules
sys.path.append(os.getcwd())

from ai.decision_pipeline import decision_pipeline

async def test_mapping():
    test_cases = [
        ("insulin", "Pharmaceutical & Medical Cargo", "Critical"),
        ("vaccines", "Pharmaceutical & Medical Cargo", "Critical"),
        ("fish", "Perishable / Reefer Cargo", "High"),
        ("fertilizer", "Agricultural & Food Grade Cargo", "Medium"),
        ("car", "RO-RO (Vehicle & Machinery Cargo)", "Medium"),
        ("crude oil", "Hazardous / Dangerous Goods", "High"),
        ("explosives", "Hazardous / Dangerous Goods", "High"),
        ("emergency lamp", "Containerized General Cargo", "Standard"),
        ("electronics", "Containerized General Cargo", "Standard"),
        ("furniture", "Containerized General Cargo", "Standard"),
        ("decorative statue", "Containerized General Cargo", "Low"),
        ("sand", "Bulk Dry Cargo", "Low"),
        ("coal", "Bulk Dry Cargo", "Medium"),
        ("military ordinance", "Military / Government Cargo", "High")
    ]
    
    print(f"{'INPUT':<20} | {'DOMAIN':<40} | {'PRIORITY':<10} | {'STATUS'}")
    print("-" * 85)
    
    passed_all = True
    for product, expected_domain, expected_priority in test_cases:
        result = await decision_pipeline.process(product, "Test Address")
        
        status = "✅ PASS" if (result.domain == expected_domain and result.priority_label == expected_priority) else "❌ FAIL"
        if status == "❌ FAIL":
            passed_all = False
            
        print(f"{product:<20} | {result.domain:<40} | {result.priority_label:<10} | {status}")
        if status == "❌ FAIL":
            print(f"   EXPECTED: {expected_domain} | {expected_priority}")
            
    if passed_all:
        print("\n🎉 All Ω-GELIN core mapping tests passed!")
    else:
        print("\n⚠️ Some tests failed. Please check the mapping logic.")

if __name__ == "__main__":
    asyncio.run(test_mapping())
