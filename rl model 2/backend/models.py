from datetime import datetime
from typing import Optional, List
from sqlmodel import SQLModel, Field, Relationship

class Warehouse(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    address: str
    latitude: float
    longitude: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DeliveryPartner(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    vehicle_type: str  # e.g., "Truck", "Drone", "EV"
    capacity: float
    status: str = Field(default="available")  # "available", "busy", "offline"

class Delivery(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    product_name: str
    destination_address: str
    destination_lat: float
    destination_lng: float
    status: str = Field(default="pending")  # "pending", "grouped", "in_transit", "delivered"
    priority_score: Optional[float] = None  # To be filled by AI
    confidence_score: Optional[float] = None # To be filled by AI
    created_at: datetime = Field(default_factory=datetime.utcnow)
    warehouse_id: Optional[int] = Field(default=None, foreign_key="warehouse.id")
    
class Route(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    origin_lat: float
    origin_lng: float
    destination_lat: float
    destination_lng: float
    polyline: str
    distance_km: float
    duration_mins: float
    created_at: datetime = Field(default_factory=datetime.utcnow)

class DecisionLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    delivery_id: int = Field(foreign_key="delivery.id")
    action_taken: str
    explanation: str  # To be filled by AI/Ethics logic later
    metadata_json: Optional[str] = None # For extensible AI outputs
    timestamp: datetime = Field(default_factory=datetime.utcnow)
