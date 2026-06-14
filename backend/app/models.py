from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON, Text, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum

class OrderStatus(str, enum.Enum):
    INTAKE = "intake"
    PRESCRIPTION_VERIFIED = "prescription_verified"
    LENS_PICKED = "lens_picked"
    CUTTING = "cutting"
    COATING = "coating"
    QC = "qc"
    REWORK = "rework"
    READY = "ready"
    DISPATCHED = "dispatched"
    DELIVERED = "delivered"

class OrderSource(str, enum.Enum):
    STORE = "store"
    ONLINE = "online"
    OPTICIAN_PARTNER = "optician_partner"

class LensType(str, enum.Enum):
    SINGLE_VISION = "single_vision"
    BIFOCAL = "bifocal"
    PROGRESSIVE = "progressive"

class LensIndex(str, enum.Enum):
    I150 = "1.50"
    I160 = "1.60"
    I167 = "1.67"
    I174 = "1.74"

class CoatingType(str, enum.Enum):
    ANTI_REFLECTIVE = "anti_reflective"
    BLUE_LIGHT = "blue_light"
    PHOTOCHROMIC = "photochromic"
    TRANSITIONS = "transitions"

class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String, unique=True, index=True, nullable=False)
    customer_name = Column(String, nullable=False)
    customer_email = Column(String)
    customer_phone = Column(String)

    prescription = Column(JSON, nullable=False)
    lens_type = Column(String, nullable=False)
    lens_index = Column(String, nullable=False)
    coating = Column(String, nullable=False)
    frame_id = Column(String, nullable=False)
    frame_name = Column(String)

    source = Column(String, nullable=False)
    store_location = Column(String)

    status = Column(String, default=OrderStatus.INTAKE, nullable=False)
    sla_hours = Column(Integer, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    delivered_at = Column(DateTime(timezone=True))

    predicted_breach_at = Column(DateTime(timezone=True))
    ai_risk_score = Column(Integer, default=0)
    delay_reason = Column(Text)

    status_history = relationship("StatusHistory", back_populates="order", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="order", cascade="all, delete-orphan")

class StatusHistory(Base):
    __tablename__ = "status_history"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    from_status = Column(String)
    to_status = Column(String, nullable=False)
    changed_by = Column(String)
    reason = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    order = relationship("Order", back_populates="status_history")

class LensInventory(Base):
    __tablename__ = "lens_inventory"

    id = Column(Integer, primary_key=True, index=True)
    lens_type = Column(String, nullable=False)
    lens_index = Column(String, nullable=False)
    coating = Column(String, nullable=False)
    power_range_min = Column(Float, nullable=False)
    power_range_max = Column(Float, nullable=False)
    quantity = Column(Integer, default=0)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class OrderHistory(Base):
    __tablename__ = "order_history"

    id = Column(Integer, primary_key=True, index=True)
    lens_type = Column(String, nullable=False)
    stage = Column(String, nullable=False)
    avg_duration_hours = Column(Float, nullable=False)
    sample_size = Column(Integer, default=1)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    alert_type = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String, default="warning")
    sent = Column(Boolean, default=False)
    sent_via = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    order = relationship("Order", back_populates="alerts")
