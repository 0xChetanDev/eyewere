import math
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Order, OrderHistory, Alert, OrderStatus
from app.database import SessionLocal

class TATPredictor:
    """
    AI-powered TAT (Turnaround Time) Prediction Engine
    Uses historical data + current stage progress to predict SLA breaches
    """

    STAGE_SEQUENCE = [
        OrderStatus.INTAKE,
        OrderStatus.PRESCRIPTION_VERIFIED,
        OrderStatus.LENS_PICKED,
        OrderStatus.CUTTING,
        OrderStatus.COATING,
        OrderStatus.QC,
        OrderStatus.READY,
        OrderStatus.DISPATCHED,
        OrderStatus.DELIVERED
    ]

    DEFAULT_STAGE_TIMES = {
        OrderStatus.INTAKE: 0.5,
        OrderStatus.PRESCRIPTION_VERIFIED: 1.0,
        OrderStatus.LENS_PICKED: 2.0,
        OrderStatus.CUTTING: 4.0,
        OrderStatus.COATING: 3.0,
        OrderStatus.QC: 2.0,
        OrderStatus.REWORK: 8.0,
        OrderStatus.READY: 1.0,
        OrderStatus.DISPATCHED: 24.0,
        OrderStatus.DELIVERED: 0.0
    }

    @classmethod
    def get_stage_index(cls, status: str) -> int:
        try:
            return cls.STAGE_SEQUENCE.index(status)
        except ValueError:
            return 0

    @classmethod
    def get_historical_avg(cls, db: Session, lens_type: str, stage: str) -> float:
        history = db.query(OrderHistory).filter(
            OrderHistory.lens_type == lens_type,
            OrderHistory.stage == stage
        ).first()

        if history:
            return history.avg_duration_hours
        return cls.DEFAULT_STAGE_TIMES.get(stage, 2.0)

    @classmethod
    def predict_breach(cls, db: Session, order: Order) -> Dict[str, Any]:
        now = datetime.now(timezone.utc)
        elapsed_hours = (now - order.created_at).total_seconds() / 3600

        current_stage_idx = cls.get_stage_index(order.status)
        total_stages = len(cls.STAGE_SEQUENCE)
        stages_remaining = total_stages - current_stage_idx - 1

        remaining_time = 0.0
        stage_predictions = []

        for i in range(current_stage_idx + 1, total_stages):
            stage = cls.STAGE_SEQUENCE[i]
            avg_time = cls.get_historical_avg(db, order.lens_type, stage)
            remaining_time += avg_time
            stage_predictions.append({
                'stage': stage,
                'predicted_hours': avg_time
            })

        if order.status == OrderStatus.REWORK:
            rework_time = cls.get_historical_avg(db, order.lens_type, OrderStatus.REWORK)
            remaining_time += rework_time

        predicted_total = elapsed_hours + remaining_time
        will_breach = predicted_total > order.sla_hours
        hours_remaining = order.sla_hours - elapsed_hours

        if hours_remaining <= 0:
            risk_score = 100
        else:
            base_risk = min(100, (elapsed_hours / order.sla_hours) * 100)
            complexity_multiplier = {
                'single_vision': 1.0,
                'bifocal': 1.2,
                'progressive': 1.4
            }.get(order.lens_type, 1.0)
            rework_penalty = 25 if order.status == OrderStatus.REWORK else 0
            risk_score = min(100, base_risk * complexity_multiplier + rework_penalty)

        return {
            'risk_score': round(risk_score, 1),
            'predicted_total_hours': round(predicted_total, 2),
            'will_breach': will_breach,
            'hours_remaining': round(hours_remaining, 2),
            'stages_remaining': stages_remaining,
            'avg_time_per_remaining_stage': round(remaining_time / max(stages_remaining, 1), 2),
            'stage_predictions': stage_predictions,
            'elapsed_hours': round(elapsed_hours, 2)
        }

    @classmethod
    def check_all_orders(cls, db: Session, order_ids: Optional[List[int]] = None) -> List[Dict[str, Any]]:
        query = db.query(Order).filter(
            Order.status.notin_([OrderStatus.DELIVERED])
        )

        if order_ids:
            query = query.filter(Order.id.in_(order_ids))

        orders = query.all()
        results = []

        for order in orders:
            prediction = cls.predict_breach(db, order)

            order.ai_risk_score = int(prediction['risk_score'])
            if prediction['will_breach']:
                order.predicted_breach_at = datetime.now(timezone.utc) + timedelta(
                    hours=prediction['predicted_total_hours'] - order.sla_hours
                )
            else:
                order.predicted_breach_at = None

            if prediction['risk_score'] > 80:
                existing = db.query(Alert).filter(
                    Alert.order_id == order.id,
                    Alert.alert_type == 'breach_risk',
                    Alert.sent == False
                ).first()

                if not existing:
                    alert = Alert(
                        order_id=order.id,
                        alert_type='breach_risk',
                        message=f"Order {order.order_number} at {prediction['risk_score']}% breach risk! "
                                f"Predicted total: {prediction['predicted_total_hours']}h vs SLA: {order.sla_hours}h",
                        severity='critical' if prediction['risk_score'] > 90 else 'warning',
                        sent=False
                    )
                    db.add(alert)

            results.append({
                'order_id': order.id,
                'order_number': order.order_number,
                'prediction': prediction
            })

        db.commit()
        return results

class InventoryAI:
    @staticmethod
    def check_availability(db: Session, prescription: Dict[str, float], 
                          lens_type: str, lens_index: str, coating: str) -> Dict[str, Any]:
        from app.models import LensInventory

        sphere_right = prescription.get('sphere_right', 0)
        sphere_left = prescription.get('sphere_left', 0)
        max_sphere = max(abs(sphere_right), abs(sphere_left))

        inventory = db.query(LensInventory).filter(
            LensInventory.lens_type == lens_type,
            LensInventory.lens_index == lens_index,
            LensInventory.coating == coating,
            LensInventory.power_range_min <= max_sphere,
            LensInventory.power_range_max >= max_sphere,
            LensInventory.quantity > 0
        ).first()

        if inventory:
            return {
                'in_stock': True,
                'sla_hours': 24,
                'available_quantity': inventory.quantity,
                'message': 'Lens available in stock - Express processing (24h SLA)',
                'closest_match': {
                    'power_range': f"{inventory.power_range_min} to {inventory.power_range_max}",
                    'quantity': inventory.quantity
                }
            }

        any_stock = db.query(LensInventory).filter(
            LensInventory.lens_type == lens_type,
            LensInventory.lens_index == lens_index,
            LensInventory.coating == coating,
            LensInventory.quantity > 0
        ).order_by(
            func.abs(LensInventory.power_range_min - max_sphere)
        ).first()

        return {
            'in_stock': False,
            'sla_hours': 72,
            'available_quantity': 0,
            'message': 'Lens not in stock - Standard processing (72h SLA)',
            'closest_match': {
                'power_range': f"{any_stock.power_range_min} to {any_stock.power_range_max}" if any_stock else None,
                'quantity': any_stock.quantity if any_stock else 0
            } if any_stock else None
        }
