from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class LensType(str, Enum):
    single_vision = "single_vision"
    bifocal = "bifocal"
    progressive = "progressive"

class LensIndex(str, Enum):
    i150 = "1.50"
    i160 = "1.60"
    i167 = "1.67"
    i174 = "1.74"

class CoatingType(str, Enum):
    anti_reflective = "anti_reflective"
    blue_light = "blue_light"
    photochromic = "photochromic"
    transitions = "transitions"

class OrderSource(str, Enum):
    store = "store"
    online = "online"
    optician_partner = "optician_partner"

class Prescription(BaseModel):
    sphere_right: float
    sphere_left: float
    cylinder_right: Optional[float] = 0.0
    cylinder_left: Optional[float] = 0.0
    axis_right: Optional[int] = 0
    axis_left: Optional[int] = 0
    pd: Optional[float] = None

class InventoryCheckRequest(BaseModel):
    prescription: Prescription
    lens_type: LensType
    lens_index: LensIndex
    coating: CoatingType

class InventoryCheckResponse(BaseModel):
    in_stock: bool
    sla_hours: int
    available_quantity: int
    message: str
    closest_match: Optional[Dict[str, Any]] = None

class OrderCreate(BaseModel):
    customer_name: str
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    prescription: Prescription
    lens_type: LensType
    lens_index: LensIndex
    coating: CoatingType
    frame_id: str
    frame_name: Optional[str] = None
    source: OrderSource
    store_location: Optional[str] = None

class OrderUpdate(BaseModel):
    status: Optional[str] = None
    delay_reason: Optional[str] = None

class OrderResponse(BaseModel):
    id: int
    order_number: str
    customer_name: str
    customer_email: Optional[str]
    customer_phone: Optional[str]
    prescription: Dict[str, Any]
    lens_type: str
    lens_index: str
    coating: str
    frame_id: str
    frame_name: Optional[str]
    source: str
    store_location: Optional[str]
    status: str
    sla_hours: int
    created_at: datetime
    updated_at: Optional[datetime]
    delivered_at: Optional[datetime]
    predicted_breach_at: Optional[datetime]
    ai_risk_score: int
    delay_reason: Optional[str]
    time_remaining_hours: Optional[float] = None
    is_breached: bool = False

    class Config:
        from_attributes = True

class StatusHistoryResponse(BaseModel):
    id: int
    order_id: int
    from_status: Optional[str]
    to_status: str
    changed_by: Optional[str]
    reason: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class AlertResponse(BaseModel):
    id: int
    order_id: int
    alert_type: str
    message: str
    severity: str
    sent: bool
    sent_via: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_orders: int
    active_orders: int
    breached_orders: int
    high_risk_orders: int
    avg_processing_time: float
    orders_by_status: Dict[str, int]
    orders_by_lens_type: Dict[str, int]

class PredictRequest(BaseModel):
    order_ids: Optional[List[int]] = None

class PredictResponse(BaseModel):
    checked: int
    predictions: List[Dict[str, Any]]
