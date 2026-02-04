"""
Ω-GELIN API Endpoints
Implements the complete ethical logistics API with:
- Delivery request processing via hierarchical pipeline
- System status monitoring
- Fairness auditing
- Economic viability metrics
- Human override handling
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from datetime import datetime
import uuid

import schemas
from services.maps import maps_service
from services.connectivity_manager import connectivity_manager, degradation_handler
from ai.decision_pipeline import decision_pipeline, DecisionOutcome
from ai.ethics import ethics_engine
from ai.rl_optimizer import rl_optimizer
from ai.learning_logger import learning_logger
from ai.ethical_profiles import ethical_adapter
from ai.confidence_engine import confidence_engine
from ai.override_handler import override_handler
from ai.simulator import ethical_simulator
from ai.validator import scenario_validator
from ai.metrics import decision_metrics
from ai.fairness_auditor import fairness_auditor
from ai.economic_calculator import economic_calculator
# ETHOS-Logic Real-Time imports
from ai.realtime_context import context_fusion_engine
from ai.realtime_scoring import realtime_scoring_engine
from ai.event_detector import event_detector
from ai.realtime_vrp import ethical_vrp
from ai.eta_notifier import eta_notifier
from ai.operations_dashboard import operations_dashboard
from ai.bias_detector import bias_detector
from ai.driver_scorer import driver_scorer, DeliveryEvent
from ai.capacity_optimizer import capacity_optimizer

router = APIRouter()


# ============ CORE DELIVERY ENDPOINTS ============

@router.get("/reverse-geocode")
async def reverse_geocode(lat: float, lng: float):
    """Converts lat/lng into a human-readable address."""
    try:
        result = await maps_service.reverse_geocode(lat, lng)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/geocode-destination", response_model=schemas.GeocodeResponse)
async def geocode_destination(delivery: schemas.DeliveryCreate):
    """Accepts a destination address and returns lat/lng."""
    try:
        result = await maps_service.geocode(delivery.destination_address)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def detect_region(lat: float, lng: float) -> str:
    """Helper to detect delivery region based on coordinates."""
    # Simplified logic: Mumbai/Pune area as Urban
    if 18.0 <= lat <= 20.0 and 72.0 <= lng <= 74.0:
        return "urban_metro"
    # Placeholder for other regions
    elif 15.0 <= lat <= 22.0 and 70.0 <= lng <= 78.0:
        return "suburban_cluster"
    return "rural_remote"


@router.post("/submit-delivery-request", response_model=schemas.DeliveryResponse)
async def submit_delivery_request(delivery: schemas.DeliveryCreate):
    """
    Creates a new delivery request using the full hierarchical decision pipeline.
    Returns prioritization, explanations, and confidence scores.
    """
    try:
        # Get coordinates
        coords = await maps_service.geocode(delivery.destination_address)
        
        # Get system status
        system_status = connectivity_manager.get_status()
        
        # Detect region from coordinates
        region = detect_region(coords["lat"], coords["lng"])
        
        # Process through hierarchical pipeline
        context = {
            "hours_since_order": 0,
            "region": region
        }
        pipeline_result = await decision_pipeline.process(
            delivery.product_name,
            delivery.destination_address,
            context
        )
        
        # Log for fairness auditing
        fairness_auditor.log_delivery({
            "id": uuid.uuid4().int % 10000,
            "product_name": delivery.product_name,
            "priority_score": pipeline_result.priority_score,
            "priority_label": pipeline_result.priority_label,
            "confidence_score": pipeline_result.confidence_score,
            "hierarchy_tier": pipeline_result.hierarchy_tier,
            "region": context["region"],
            "wait_hours": 0
        })
        
        # Log for economic analysis
        economic_calculator.log_decision({
            "priority_label": pipeline_result.priority_label,
            "domain": pipeline_result.domain,
            "human_review_required": pipeline_result.requires_human_review
        })
        
        return schemas.DeliveryResponse(
            id=uuid.uuid4().int % 10000,
            product_name=delivery.product_name,
            destination_address=delivery.destination_address,
            destination_lat=coords["lat"],
            destination_lng=coords["lng"],
            status="pending" if pipeline_result.outcome != DecisionOutcome.HUMAN_REVIEW else "awaiting_review",
            priority_score=pipeline_result.priority_score,
            priority_label=pipeline_result.priority_label,
            domain=pipeline_result.domain,
            hierarchy_tier=pipeline_result.hierarchy_tier,
            confidence_score=pipeline_result.confidence_score,
            confidence_status=pipeline_result.metadata.get("confidence_status", "Calculated"),
            requires_human_review=pipeline_result.requires_human_review,
            explanation=pipeline_result.explanations["customer"],
            partner_explanation=pipeline_result.explanations["partner"],
            counterfactual=pipeline_result.counterfactual,
            regional_profile=pipeline_result.metadata.get("hierarchy_label", f"Regional: {region}"),
            system_mode=system_status.mode.value,
            created_at=datetime.utcnow()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/get-route", response_model=schemas.RouteResponse)
async def get_route(origin: str, destination: str):
    """Returns the route between two points with graceful degradation."""
    try:
        route = await degradation_handler.get_route_with_fallback(
            origin, destination, maps_service
        )
        return schemas.RouteResponse(
            polyline=route.get("polyline", ""),
            distance_km=route.get("distance_km", 0),
            duration_mins=route.get("duration_mins", 0),
            source=route.get("source"),
            warning=route.get("warning"),
            error=route.get("error")
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get-delivery-groups", response_model=List[schemas.DeliveryGroupResponse])
async def get_delivery_groups(warehouse: Optional[dict] = None):
    """
    Returns groups of deliveries optimized for ethical and operational efficiency.
    Uses RL for operational optimization only (safe zone).
    """
    # Mock data for active deliveries and partners
    mock_deliveries = [
        {"id": 101, "product_name": "Life-saving Meds", "mrs_score": 0.95, "priority_score": 0.95, "lat": 34.05, "lng": -118.24},
        {"id": 102, "product_name": "Standard Parcel", "mrs_score": 0.25, "priority_score": 0.25, "lat": 34.06, "lng": -118.25}
    ]
    mock_partners = [
        {"id": "p-001", "name": "EV-Truck Alpha", "capacity": 5}
    ]
    
    results = await degradation_handler.optimize_deliveries_with_fallback(
        mock_deliveries, mock_partners, rl_optimizer, warehouse
    )
    return results


# ============ SYSTEM STATUS ENDPOINTS ============

@router.get("/system-status", response_model=schemas.SystemStatus)
async def get_system_status():
    """
    Get current system operational status.
    Shows degradation mode and available services.
    """
    status = await connectivity_manager.check_connectivity()
    return schemas.SystemStatus(
        mode=status.mode.value,
        google_maps_available=status.google_maps_available,
        rl_optimizer_available=status.rl_optimizer_available,
        last_check=status.last_connectivity_check,
        degraded_components=status.degraded_components,
        message=status.message
    )


# ============ FAIRNESS & ETHICS ENDPOINTS ============

@router.get("/fairness-metrics", response_model=schemas.FairnessMetrics)
async def get_fairness_metrics():
    """
    Get fairness audit results.
    Shows Gini coefficient, regional fairness, and bias detection.
    """
    metrics = fairness_auditor.run_full_audit()
    return schemas.FairnessMetrics(
        ethical_gini_coefficient=metrics.ethical_gini_coefficient,
        regional_fairness_index=metrics.regional_fairness_index,
        priority_starvation_count=metrics.priority_starvation_count,
        geographic_bias_score=metrics.geographic_bias_score,
        urban_vs_rural_ratio=metrics.urban_vs_rural_ratio,
        recommendations=metrics.recommendations,
        audit_timestamp=metrics.audit_timestamp
    )


@router.get("/ethical-roi", response_model=schemas.EthicalROIResponse)
async def get_ethical_roi():
    """
    Get economic viability metrics for ethical logistics.
    Shows ROI, trust gain, brand value, and costs.
    """
    roi = economic_calculator.calculate_ethical_roi()
    summary = economic_calculator.get_dashboard_summary()
    
    return schemas.EthicalROIResponse(
        ethical_roi_score=roi.ethical_roi_score,
        trust_gain_value=roi.trust_gain_value,
        brand_value_impact=roi.brand_value_impact,
        regulatory_safety_value=roi.regulatory_safety_value,
        delay_cost=roi.delay_cost,
        operational_overhead=roi.operational_overhead,
        net_ethical_value=roi.net_ethical_value,
        period=roi.period,
        verdict=summary["verdict"]
    )


# ============ HUMAN OVERRIDE ENDPOINTS ============

@router.get("/override-reasons")
async def get_override_reasons():
    """Get list of valid override reasons for UI selection."""
    return override_handler.get_override_reasons()


@router.post("/human-override", response_model=schemas.OverrideResponse)
async def apply_override(request: schemas.OverrideRequest):
    """
    Apply human correction to AI decision.
    Requires mandatory reason selection.
    Core ethical rules are protected from modification.
    """
    # Mock lookup of original decision
    original = {"mrs_score": 0.6, "priority_label": "High"}
    
    result = override_handler.process_override(
        request.delivery_id,
        original,
        {"priority_label": request.new_priority},
        request.reason,
        request.operator_id
    )
    
    if result["status"] == "error":
        raise HTTPException(status_code=400, detail=result["message"])
    
    return schemas.OverrideResponse(**result)


@router.get("/override-stats")
async def get_override_stats():
    """Get statistics on override patterns for analysis."""
    return override_handler.get_override_stats()


# ============ SIMULATION & TESTING ENDPOINTS ============

@router.get("/run-ethics-simulation", response_model=schemas.SimulationResponse)
async def run_ethics_simulation():
    """
    Ethical Digital Twin: Compare Ω-GELIN vs pure efficiency strategy.
    """
    mock_deliveries = [
        {"product_name": "Medical Supplies", "mrs_score": 0.9},
        {"product_name": "Groceries", "mrs_score": 0.3}
    ]
    return ethical_simulator.run_simulation(mock_deliveries)


@router.get("/performance-metrics", response_model=schemas.PerformanceMetrics)
async def get_performance_metrics():
    """Get real-time decision quality and ethical compliance metrics."""
    return decision_metrics.get_performance_snapshot()


@router.get("/decision-explanation", response_model=schemas.DecisionExplanation)
async def decision_explanation(delivery_id: int):
    """Returns a detailed explanation for an AI decision."""
    return schemas.DecisionExplanation(
        delivery_id=delivery_id,
        action="Prioritized based on ethical classification",
        reasoning="Product identified through hierarchical pipeline; destination analyzed for urgency.",
        ethics_alignment=0.99,
        hierarchy_tier="Health & Medical"
    )


# ============ VALIDATION ENDPOINTS ============

@router.post("/validate-scenario")
async def validate_scenario(scenario: schemas.ValidationScenario):
    """
    Validate system behavior against expected priority ordering.
    For testing ethical decision consistency.
    """
    results = []
    for product in scenario.products:
        pipeline_result = await decision_pipeline.process(product, "Test Address")
        results.append({
            "product": product,
            "priority_score": pipeline_result.priority_score,
            "priority_label": pipeline_result.priority_label,
            "domain": pipeline_result.domain
        })
    
    # Sort by priority score
    actual_order = [r["product"] for r in sorted(results, key=lambda x: x["priority_score"], reverse=True)]
    
    passed = actual_order == scenario.expected_priority_order
    
    return schemas.ValidationResult(
        scenario_name=scenario.scenario_name,
        passed=passed,
        expected=scenario.expected_priority_order,
        actual=actual_order,
        deviation=None if passed else f"Order mismatch at positions: {[i for i, (a, e) in enumerate(zip(actual_order, scenario.expected_priority_order)) if a != e]}",
        confidence=0.95 if passed else 0.5
    )


# ============ ETHOS-Logic REAL-TIME ENDPOINTS ============

@router.get("/dashboard", tags=["ETHOS-Logic"])
async def get_dashboard():
    """Get complete operations dashboard data."""
    return operations_dashboard.get_dashboard_data()


@router.get("/dashboard/stats", tags=["ETHOS-Logic"])
async def get_dashboard_stats():
    """Get dashboard statistics only."""
    return operations_dashboard.get_stats_only()


@router.get("/dashboard/map", tags=["ETHOS-Logic"])
async def get_dashboard_map():
    """Get live map data."""
    return operations_dashboard.get_map_data()


@router.get("/dashboard/predictions", tags=["ETHOS-Logic"])
async def get_dashboard_predictions():
    """Get predictions for operations."""
    return operations_dashboard.get_predictions()


@router.get("/dashboard/alerts", tags=["ETHOS-Logic"])
async def get_dashboard_alerts():
    """Get active alerts."""
    return operations_dashboard.get_alerts()


@router.post("/dashboard/alerts/{alert_id}/acknowledge", tags=["ETHOS-Logic"])
async def acknowledge_alert(alert_id: str):
    """Acknowledge a dashboard alert."""
    success = operations_dashboard.acknowledge_alert(alert_id)
    return {"acknowledged": success, "alert_id": alert_id}


@router.get("/events", tags=["ETHOS-Logic"])
async def detect_events(lat: float = 19.0760, lng: float = 72.8777):
    """Detect all active events affecting deliveries."""
    return event_detector.detect_all_events(lat, lng)


@router.get("/events/route-impact", tags=["ETHOS-Logic"])
async def get_route_impact(origin: str, destination: str, lat: float = 19.0760, lng: float = 72.8777):
    """Calculate event impact for a specific route."""
    return event_detector.calculate_impact_for_route(origin, destination, lat, lng)


@router.get("/fairness/audit", tags=["ETHOS-Logic"])
async def run_fairness_audit():
    """Run a complete fairness audit on current deliveries."""
    # Get sample deliveries for audit
    sample_deliveries = [
        {"destination_address": "Mumbai, Maharashtra", "priority_score": 0.7},
        {"destination_address": "Pune, Maharashtra", "priority_score": 0.5},
        {"destination_address": "Delhi, NCR", "priority_score": 0.8},
    ]
    return bias_detector.run_full_audit(sample_deliveries)


@router.get("/fairness/summary", tags=["ETHOS-Logic"])
async def get_fairness_summary():
    """Get fairness status summary."""
    return bias_detector.get_fairness_summary()


@router.get("/fairness/alerts", tags=["ETHOS-Logic"])
async def get_bias_alerts():
    """Get active bias alerts."""
    return bias_detector.get_active_alerts()


@router.get("/drivers/{driver_id}/score", tags=["ETHOS-Logic"])
async def get_driver_score(driver_id: str):
    """Get driver ethics score and dashboard."""
    return driver_scorer.get_driver_dashboard(driver_id)


@router.get("/drivers/leaderboard", tags=["ETHOS-Logic"])
async def get_driver_leaderboard(limit: int = 10):
    """Get driver leaderboard."""
    return driver_scorer.get_leaderboard(limit)


@router.post("/drivers/{driver_id}/delivery", tags=["ETHOS-Logic"])
async def score_driver_delivery(
    driver_id: str,
    delivery_id: str,
    was_on_time: bool = True,
    delay_minutes: int = 0,
    priority_respected: bool = True,
    customer_rating: Optional[float] = None,
    distance_km: float = 5.0,
    duration_mins: float = 20.0
):
    """Score a driver's delivery."""
    event = DeliveryEvent(
        delivery_id=delivery_id,
        driver_id=driver_id,
        timestamp=datetime.utcnow(),
        was_on_time=was_on_time,
        delay_minutes=delay_minutes,
        priority_respected=priority_respected,
        customer_rating=customer_rating,
        handling_issues=[],
        ethical_override_used=False,
        distance_km=distance_km,
        duration_mins=duration_mins
    )
    return driver_scorer.score_delivery(event)


@router.get("/capacity/optimize", tags=["ETHOS-Logic"])
async def optimize_capacity():
    """Run capacity optimization."""
    return capacity_optimizer.optimize()


@router.get("/capacity/predictions", tags=["ETHOS-Logic"])
async def get_capacity_predictions(hours: int = 6):
    """Get demand predictions for next N hours."""
    return {"predictions": capacity_optimizer.get_predictions(hours)}


@router.post("/scoring/realtime", tags=["ETHOS-Logic"])
async def realtime_score(request: schemas.RealtimeScoringRequest):
    """Get real-time priority scoring for a delivery."""
    context_data = {
        "product_name": request.product_name,
        "destination_address": request.destination_address,
    }
    score_data = await realtime_scoring_engine.score_delivery(context_data)
    return score_data


@router.get("/context/{delivery_id}", tags=["ETHOS-Logic"])
async def get_delivery_context(delivery_id: str):
    """Get full context analysis for a delivery."""
    context_data = {
        "product_name": "Sample Product",
        "destination_address": "Mumbai, Maharashtra",
        "images": []
    }
    return await context_fusion_engine.get_full_context(context_data)

