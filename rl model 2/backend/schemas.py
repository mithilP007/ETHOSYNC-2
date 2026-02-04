from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class DeliveryBase(BaseModel):
    product_name: str
    destination_address: str


class DeliveryCreate(DeliveryBase):
    pass


class DeliveryResponse(DeliveryBase):
    id: int
    destination_lat: float
    destination_lng: float
    status: str
    priority_score: Optional[float] = None
    priority_label: Optional[str] = None
    domain: Optional[str] = None  # New: Domain classification
    hierarchy_tier: Optional[int] = None  # New: Ethical tier
    confidence_score: Optional[float] = None
    confidence_status: Optional[str] = None
    requires_human_review: Optional[bool] = False  # New
    explanation: Optional[str] = None  # Customer-facing
    partner_explanation: Optional[str] = None  # New: Partner-facing
    counterfactual: Optional[str] = None
    regional_profile: Optional[str] = None
    system_mode: Optional[str] = None  # New: Online/Limited/Offline
    created_at: datetime


class StakeholderExplanation(BaseModel):
    """Stakeholder-specific explanations."""
    customer: str
    partner: str
    auditor: str
    counterfactual: str


class SystemStatus(BaseModel):
    """System operational status."""
    mode: str  # online, limited_connectivity, offline
    google_maps_available: bool
    rl_optimizer_available: bool
    last_check: datetime
    degraded_components: List[str]
    message: str


class FairnessMetrics(BaseModel):
    """Fairness audit results."""
    ethical_gini_coefficient: float
    regional_fairness_index: float
    priority_starvation_count: int
    geographic_bias_score: float
    urban_vs_rural_ratio: float
    recommendations: List[str]
    audit_timestamp: datetime


class EthicalROIResponse(BaseModel):
    """Economic viability metrics."""
    ethical_roi_score: float
    trust_gain_value: float
    brand_value_impact: float
    regulatory_safety_value: float
    delay_cost: float
    operational_overhead: float
    net_ethical_value: float
    period: str
    verdict: str


class PerformanceMetrics(BaseModel):
    ethical_compliance_score: float
    priority_satisfaction: float
    average_delay_reduction_pct: float
    emergency_success_rate: float
    harm_reduction_index: float
    human_override_frequency: Optional[float] = None
    resource_fairness_score: Optional[float] = None


class SimulationResponse(BaseModel):
    summary: str
    ethical_ai: dict
    baseline_efficiency: dict
    delta: dict


class OverrideRequest(BaseModel):
    delivery_id: int
    new_priority: str
    reason: str  # Must be from predefined list
    operator_id: Optional[str] = None

    class Config:
        from_attributes = True


class OverrideResponse(BaseModel):
    status: str
    message: str
    delivery_id: int
    applied_correction: Optional[Dict[str, Any]] = None
    trainable_components: List[str] = []
    protected_components: List[str] = []
    learning_note: Optional[str] = None


class GeocodeResponse(BaseModel):
    address: str
    lat: float
    lng: float


class RouteResponse(BaseModel):
    polyline: str
    distance_km: float
    duration_mins: float
    source: Optional[str] = None  # New: google_maps_live, cached, estimated
    warning: Optional[str] = None  # New: Degradation warnings
    error: Optional[str] = None  # New: Error message


class DeliveryGroupResponse(BaseModel):
    partner_id: str
    partner_name: str
    deliveries: List[dict]
    route: dict
    ethical_reasoning: str
    ai_confidence: float
    degraded_mode: Optional[bool] = False  # New


class DecisionExplanation(BaseModel):
    delivery_id: int
    action: str
    reasoning: str
    ethics_alignment: Optional[float] = None
    hierarchy_tier: Optional[str] = None  # New
    audit_trail: Optional[List[Dict[str, Any]]] = None  # New


class ValidationScenario(BaseModel):
    """Test scenario for validation."""
    scenario_name: str
    products: List[str]
    expected_priority_order: List[str]


class ValidationResult(BaseModel):
    """Validation test result."""
    scenario_name: str
    passed: bool
    expected: List[str]
    actual: List[str]
    deviation: Optional[str] = None
    confidence: float


# ============ ETHOS-Logic Real-Time Schemas ============

class RealtimeDashboardStats(BaseModel):
    """Real-time dashboard statistics."""
    total_packages_today: int
    completed_deliveries: int
    in_transit: int
    pending: int
    prioritized_deliveries: int
    emergency_deliveries: int
    on_time_percentage: float
    average_delivery_time_mins: int
    average_ethical_score: float
    fairness_index: float
    last_updated: str


class LiveMapData(BaseModel):
    """Live map visualization data."""
    vehicles: List[Dict[str, Any]]
    priority_packages: List[Dict[str, Any]]
    problem_zones: List[Dict[str, Any]]
    weather: Dict[str, Any]


class DashboardPredictions(BaseModel):
    """Dashboard predictions."""
    congestion: Dict[str, Any]
    emergencies: Dict[str, Any]
    resources: Dict[str, Any]


class FullDashboardResponse(BaseModel):
    """Complete dashboard response."""
    current_stats: Dict[str, Any]
    performance: Dict[str, Any]
    live_map: LiveMapData
    alerts: List[Dict[str, Any]]
    predictions: DashboardPredictions
    last_updated: str


class DriverScoreResponse(BaseModel):
    """Driver score response."""
    driver_id: str
    score: int
    tier: str
    rank: int
    badges: List[Dict[str, Any]]
    incentive: float
    deliveries_today: int
    streak_days: int
    category_scores: Dict[str, int]


class LeaderboardResponse(BaseModel):
    """Leaderboard response."""
    top_drivers: List[Dict[str, Any]]
    total_drivers: int
    updated_at: str


class BiasAuditResponse(BaseModel):
    """Bias detection audit response."""
    overall_score: float
    all_passing: bool
    metrics: List[Dict[str, Any]]
    new_alerts: int
    total_active_alerts: int
    audit_timestamp: str


class EventDetectionResponse(BaseModel):
    """Event detection response."""
    events: List[Dict[str, Any]]
    event_count: int
    highest_severity: str
    total_eta_adjustment: float
    total_priority_boost: float
    affects_delivery: bool
    last_check: str


class CapacityOptimizationResponse(BaseModel):
    """Capacity optimization response."""
    demand_prediction: Dict[str, Any]
    current_resources: Dict[str, Any]
    recommendation: Dict[str, Any]
    timestamp: str


class RealtimeScoringRequest(BaseModel):
    """Request for real-time scoring."""
    product_name: str
    destination_address: str
    distance_km: Optional[float] = 10.0
    time_window_hours: Optional[float] = 24.0
    order_notes: Optional[str] = ""
    is_repeat_customer: Optional[bool] = False


class RealtimeScoringResponse(BaseModel):
    """Real-time scoring response."""
    final_score: float
    operational_score: float
    ethical_boost: float
    priority_label: str
    components: Dict[str, float]
    explanation: str
    factors: List[Dict[str, Any]]

