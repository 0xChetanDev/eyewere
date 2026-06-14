from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta, timezone
import random
import string

from app.models import Order, StatusHistory, LensInventory, OrderHistory, Alert
from app import schemas
from app.ai_engine import InventoryAI, TATPredictor

def generate_order_number() -> str:
    chars = string.ascii_uppercase + string.digits
    return f"EYE-{''.join(random.choices(chars, k=6))}"

# ============ INVENTORY ============

def check_inventory(db: Session, check_data: schemas.InventoryCheckRequest) -> schemas.InventoryCheckResponse:
    result = InventoryAI.check_availability(
        db, 
        check_data.prescription.dict(),
        check_data.lens_type.value,
        check_data.lens_index.value,
        check_data.coating.value
    )
    return schemas.InventoryCheckResponse(**result)

def get_inventory(db: Session, skip: int = 0, limit: int = 100):
    return db.query(LensInventory).offset(skip).limit(limit).all()

def create_inventory_item(db: Session, item_data: Dict[str, Any]):
    db_item = LensInventory(**item_data)
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

# ============ ORDERS ============

def create_order(db: Session, order: schemas.OrderCreate) -> Order:
    inventory_result = InventoryAI.check_availability(
        db,
        order.prescription.dict(),
        order.lens_type.value,
        order.lens_index.value,
        order.coating.value
    )

    order_number = generate_order_number()

    db_order = Order(
        order_number=order_number,
        customer_name=order.customer_name,
        customer_email=order.customer_email,
        customer_phone=order.customer_phone,
        prescription=order.prescription.dict(),
        lens_type=order.lens_type.value,
        lens_index=order.lens_index.value,
        coating=order.coating.value,
        frame_id=order.frame_id,
        frame_name=order.frame_name,
        source=order.source.value,
        store_location=order.store_location,
        sla_hours=inventory_result['sla_hours'],
        status='intake'
    )

    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    history = StatusHistory(
        order_id=db_order.id,
        to_status='intake',
        changed_by='system',
        reason='Order created'
    )
    db.add(history)
    db.commit()

    return db_order

def get_order(db: Session, order_id: int) -> Optional[Order]:
    return db.query(Order).filter(Order.id == order_id).first()

def get_order_by_number(db: Session, order_number: str) -> Optional[Order]:
    return db.query(Order).filter(Order.order_number == order_number).first()

def get_orders(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    status: Optional[str] = None,
    lens_type: Optional[str] = None,
    store_location: Optional[str] = None,
    search: Optional[str] = None
) -> List[Order]:
    query = db.query(Order)

    if status:
        query = query.filter(Order.status == status)
    if lens_type:
        query = query.filter(Order.lens_type == lens_type)
    if store_location:
        query = query.filter(Order.store_location == store_location)
    if search:
        query = query.filter(
            Order.order_number.ilike(f"%{search}%") |
            Order.customer_name.ilike(f"%{search}%")
        )

    return query.order_by(desc(Order.created_at)).offset(skip).limit(limit).all()

def update_order_status(db: Session, order_id: int, update: schemas.OrderUpdate, changed_by: str = 'system') -> Optional[Order]:
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if not db_order:
        return None

    old_status = db_order.status

    if update.status:
        db_order.status = update.status

        history = StatusHistory(
            order_id=order_id,
            from_status=old_status,
            to_status=update.status,
            changed_by=changed_by,
            reason=update.delay_reason or f"Status changed from {old_status} to {update.status}"
        )
        db.add(history)

        if update.status == 'rework':
            alert = Alert(
                order_id=order_id,
                alert_type='qc_fail',
                message=f"QC failed for order {db_order.order_number}. Sent to rework.",
                severity='warning',
                sent=False
            )
            db.add(alert)

        if update.status == 'delivered':
            db_order.delivered_at = datetime.now(timezone.utc)

    if update.delay_reason:
        db_order.delay_reason = update.delay_reason

    db_order.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(db_order)

    TATPredictor.predict_breach(db, db_order)
    db.commit()

    return db_order

def delete_order(db: Session, order_id: int) -> bool:
    db_order = db.query(Order).filter(Order.id == order_id).first()
    if db_order:
        db.delete(db_order)
        db.commit()
        return True
    return False

# ============ STATUS HISTORY ============

def get_status_history(db: Session, order_id: int) -> List[StatusHistory]:
    return db.query(StatusHistory).filter(
        StatusHistory.order_id == order_id
    ).order_by(desc(StatusHistory.created_at)).all()

# ============ DASHBOARD & STATS ============

def get_dashboard_stats(db: Session) -> Dict[str, Any]:
    total = db.query(Order).count()
    active = db.query(Order).filter(Order.status != 'delivered').count()
    breached = db.query(Order).filter(
        Order.status != 'delivered',
        Order.ai_risk_score >= 100
    ).count()
    high_risk = db.query(Order).filter(
        Order.status != 'delivered',
        Order.ai_risk_score >= 80
    ).count()

    status_counts = db.query(
        Order.status,
        func.count(Order.id)
    ).group_by(Order.status).all()

    lens_counts = db.query(
        Order.lens_type,
        func.count(Order.id)
    ).group_by(Order.lens_type).all()

    delivered = db.query(Order).filter(Order.status == 'delivered').all()
    avg_time = 0
    if delivered:
        total_time = sum(
            (o.delivered_at - o.created_at).total_seconds() / 3600 
            for o in delivered if o.delivered_at
        )
        avg_time = total_time / len(delivered)

    return {
        'total_orders': total,
        'active_orders': active,
        'breached_orders': breached,
        'high_risk_orders': high_risk,
        'avg_processing_time': round(avg_time, 2),
        'orders_by_status': {s: c for s, c in status_counts},
        'orders_by_lens_type': {lt: c for lt, c in lens_counts}
    }

def get_active_orders_with_metrics(db: Session) -> List[Dict[str, Any]]:
    orders = db.query(Order).filter(Order.status != 'delivered').order_by(desc(Order.created_at)).all()
    result = []
    now = datetime.now(timezone.utc)

    for order in orders:
        elapsed = (now - order.created_at).total_seconds() / 3600
        remaining = order.sla_hours - elapsed
        is_breached = remaining <= 0

        result.append({
            'id': order.id,
            'order_number': order.order_number,
            'customer_name': order.customer_name,
            'status': order.status,
            'lens_type': order.lens_type,
            'lens_index': order.lens_index,
            'coating': order.coating,
            'source': order.source,
            'store_location': order.store_location,
            'sla_hours': order.sla_hours,
            'created_at': order.created_at,
            'updated_at': order.updated_at,
            'ai_risk_score': order.ai_risk_score,
            'predicted_breach_at': order.predicted_breach_at,
            'delay_reason': order.delay_reason,
            'time_remaining_hours': round(remaining, 2),
            'elapsed_hours': round(elapsed, 2),
            'is_breached': is_breached
        })

    return result

# ============ ALERTS ============

def get_alerts(db: Session, unread_only: bool = False, skip: int = 0, limit: int = 50):
    query = db.query(Alert)
    if unread_only:
        query = query.filter(Alert.sent == False)
    return query.order_by(desc(Alert.created_at)).offset(skip).limit(limit).all()

def mark_alert_sent(db: Session, alert_id: int, sent_via: str = 'email'):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if alert:
        alert.sent = True
        alert.sent_via = sent_via
        db.commit()
        return alert
    return None

# ============ PREDICTIONS ============

def run_predictions(db: Session, order_ids: Optional[List[int]] = None):
    return TATPredictor.check_all_orders(db, order_ids)

# ============ SEED DATA ============

def seed_database(db: Session):
    inventory_data = [
        {'lens_type': 'single_vision', 'lens_index': '1.50', 'coating': 'anti_reflective', 'power_range_min': -6.0, 'power_range_max': 6.0, 'quantity': 50},
        {'lens_type': 'single_vision', 'lens_index': '1.60', 'coating': 'anti_reflective', 'power_range_min': -8.0, 'power_range_max': 8.0, 'quantity': 30},
        {'lens_type': 'single_vision', 'lens_index': '1.67', 'coating': 'anti_reflective', 'power_range_min': -10.0, 'power_range_max': 10.0, 'quantity': 20},
        {'lens_type': 'single_vision', 'lens_index': '1.74', 'coating': 'anti_reflective', 'power_range_min': -12.0, 'power_range_max': 12.0, 'quantity': 10},
        {'lens_type': 'single_vision', 'lens_index': '1.50', 'coating': 'blue_light', 'power_range_min': -6.0, 'power_range_max': 6.0, 'quantity': 40},
        {'lens_type': 'single_vision', 'lens_index': '1.60', 'coating': 'blue_light', 'power_range_min': -8.0, 'power_range_max': 8.0, 'quantity': 25},
        {'lens_type': 'bifocal', 'lens_index': '1.50', 'coating': 'anti_reflective', 'power_range_min': -4.0, 'power_range_max': 4.0, 'quantity': 15},
        {'lens_type': 'bifocal', 'lens_index': '1.60', 'coating': 'anti_reflective', 'power_range_min': -6.0, 'power_range_max': 6.0, 'quantity': 10},
        {'lens_type': 'progressive', 'lens_index': '1.60', 'coating': 'anti_reflective', 'power_range_min': -6.0, 'power_range_max': 6.0, 'quantity': 12},
        {'lens_type': 'progressive', 'lens_index': '1.67', 'coating': 'anti_reflective', 'power_range_min': -8.0, 'power_range_max': 8.0, 'quantity': 8},
    ]

    for item in inventory_data:
        existing = db.query(LensInventory).filter(
            LensInventory.lens_type == item['lens_type'],
            LensInventory.lens_index == item['lens_index'],
            LensInventory.coating == item['coating']
        ).first()
        if not existing:
            create_inventory_item(db, item)

    history_data = [
        {'lens_type': 'single_vision', 'stage': 'intake', 'avg_duration_hours': 0.5, 'sample_size': 100},
        {'lens_type': 'single_vision', 'stage': 'prescription_verified', 'avg_duration_hours': 1.0, 'sample_size': 95},
        {'lens_type': 'single_vision', 'stage': 'lens_picked', 'avg_duration_hours': 1.5, 'sample_size': 90},
        {'lens_type': 'single_vision', 'stage': 'cutting', 'avg_duration_hours': 3.0, 'sample_size': 88},
        {'lens_type': 'single_vision', 'stage': 'coating', 'avg_duration_hours': 2.5, 'sample_size': 85},
        {'lens_type': 'single_vision', 'stage': 'qc', 'avg_duration_hours': 1.5, 'sample_size': 82},
        {'lens_type': 'single_vision', 'stage': 'rework', 'avg_duration_hours': 6.0, 'sample_size': 5},
        {'lens_type': 'single_vision', 'stage': 'ready', 'avg_duration_hours': 0.5, 'sample_size': 80},
        {'lens_type': 'single_vision', 'stage': 'dispatched', 'avg_duration_hours': 24.0, 'sample_size': 78},
        {'lens_type': 'bifocal', 'stage': 'cutting', 'avg_duration_hours': 5.0, 'sample_size': 20},
        {'lens_type': 'bifocal', 'stage': 'coating', 'avg_duration_hours': 3.5, 'sample_size': 18},
        {'lens_type': 'progressive', 'stage': 'cutting', 'avg_duration_hours': 6.0, 'sample_size': 15},
        {'lens_type': 'progressive', 'stage': 'coating', 'avg_duration_hours': 4.0, 'sample_size': 14},
    ]

    for hist in history_data:
        existing = db.query(OrderHistory).filter(
            OrderHistory.lens_type == hist['lens_type'],
            OrderHistory.stage == hist['stage']
        ).first()
        if not existing:
            db_hist = OrderHistory(**hist)
            db.add(db_hist)

    db.commit()

    sample_orders = [
        {
            'customer_name': 'John Doe',
            'customer_email': 'john@example.com',
            'prescription': {'sphere_right': -2.5, 'sphere_left': -3.0, 'cylinder_right': 0, 'cylinder_left': 0, 'axis_right': 0, 'axis_left': 0, 'pd': 62},
            'lens_type': 'single_vision',
            'lens_index': '1.60',
            'coating': 'anti_reflective',
            'frame_id': 'FRM001',
            'frame_name': 'Classic Black',
            'source': 'store',
            'store_location': 'Downtown Store',
            'status': 'cutting',
            'sla_hours': 24
        },
        {
            'customer_name': 'Jane Smith',
            'customer_email': 'jane@example.com',
            'prescription': {'sphere_right': -5.5, 'sphere_left': -6.0, 'cylinder_right': -1.5, 'cylinder_left': -1.25, 'axis_right': 90, 'axis_left': 85, 'pd': 58},
            'lens_type': 'progressive',
            'lens_index': '1.67',
            'coating': 'blue_light',
            'frame_id': 'FRM002',
            'frame_name': 'Premium Titanium',
            'source': 'online',
            'store_location': None,
            'status': 'prescription_verified',
            'sla_hours': 72
        },
        {
            'customer_name': 'Bob Wilson',
            'customer_email': 'bob@example.com',
            'prescription': {'sphere_right': -1.0, 'sphere_left': -1.25, 'cylinder_right': 0, 'cylinder_left': 0, 'axis_right': 0, 'axis_left': 0, 'pd': 64},
            'lens_type': 'single_vision',
            'lens_index': '1.50',
            'coating': 'anti_reflective',
            'frame_id': 'FRM003',
            'frame_name': 'Budget Frame',
            'source': 'optician_partner',
            'store_location': 'Partner A',
            'status': 'qc',
            'sla_hours': 24
        },
        {
            'customer_name': 'Alice Brown',
            'customer_email': 'alice@example.com',
            'prescription': {'sphere_right': -4.0, 'sphere_left': -3.75, 'cylinder_right': -0.5, 'cylinder_left': -0.75, 'axis_right': 180, 'axis_left': 175, 'pd': 60},
            'lens_type': 'bifocal',
            'lens_index': '1.60',
            'coating': 'anti_reflective',
            'frame_id': 'FRM004',
            'frame_name': 'Reading Pro',
            'source': 'store',
            'store_location': 'Mall Store',
            'status': 'rework',
            'sla_hours': 72
        },
        {
            'customer_name': 'Charlie Davis',
            'customer_email': 'charlie@example.com',
            'prescription': {'sphere_right': -7.0, 'sphere_left': -7.5, 'cylinder_right': -2.0, 'cylinder_left': -1.75, 'axis_right': 45, 'axis_left': 135, 'pd': 56},
            'lens_type': 'single_vision',
            'lens_index': '1.74',
            'coating': 'photochromic',
            'frame_id': 'FRM005',
            'frame_name': 'Ultra Thin',
            'source': 'online',
            'store_location': None,
            'status': 'intake',
            'sla_hours': 72
        }
    ]

    for order_data in sample_orders:
        order_data['order_number'] = generate_order_number()
        db_order = Order(**order_data)
        db.add(db_order)
        db.commit()
        db.refresh(db_order)

        history = StatusHistory(
            order_id=db_order.id,
            to_status=order_data['status'],
            changed_by='system',
            reason='Seed data'
        )
        db.add(history)
        db.commit()

    return True
