from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app import crud

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    return crud.get_dashboard_stats(db)

@router.get("/active-orders")
def get_active_orders(db: Session = Depends(get_db)):
    """Get all active orders with real-time metrics"""
    return crud.get_active_orders_with_metrics(db)

@router.get("/alerts")
def get_alerts(unread_only: bool = False, db: Session = Depends(get_db)):
    """Get breach alerts"""
    alerts = crud.get_alerts(db, unread_only)
    return [{"id": a.id, "order_id": a.order_id, "type": a.alert_type, 
             "message": a.message, "severity": a.severity, 
             "sent": a.sent, "created_at": a.created_at} for a in alerts]
