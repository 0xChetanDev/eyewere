from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import schemas, crud

router = APIRouter(prefix="/orders", tags=["orders"])

@router.post("/", response_model=schemas.OrderResponse)
def create_order(order: schemas.OrderCreate, db: Session = Depends(get_db)):
    """Create new order with AI inventory check and auto SLA assignment"""
    return crud.create_order(db, order)

@router.get("/", response_model=List[schemas.OrderResponse])
def list_orders(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    lens_type: Optional[str] = None,
    store_location: Optional[str] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List orders with filters"""
    orders = crud.get_orders(db, skip, limit, status, lens_type, store_location, search)
    return _enrich_orders(orders)

@router.get("/active", response_model=List[dict])
def get_active_orders(db: Session = Depends(get_db)):
    """Get all active orders with time metrics for dashboard"""
    return crud.get_active_orders_with_metrics(db)

@router.get("/{order_id}", response_model=schemas.OrderResponse)
def get_order(order_id: int, db: Session = Depends(get_db)):
    """Get single order"""
    order = crud.get_order(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return _enrich_order(order)

@router.put("/{order_id}", response_model=schemas.OrderResponse)
def update_order(order_id: int, update: schemas.OrderUpdate, db: Session = Depends(get_db)):
    """Update order status with AI re-prediction"""
    order = crud.update_order_status(db, order_id, update, changed_by="admin")
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return _enrich_order(order)

@router.delete("/{order_id}")
def delete_order(order_id: int, db: Session = Depends(get_db)):
    """Delete order"""
    if crud.delete_order(db, order_id):
        return {"message": "Order deleted"}
    raise HTTPException(status_code=404, detail="Order not found")

@router.get("/{order_id}/history", response_model=List[schemas.StatusHistoryResponse])
def get_order_history(order_id: int, db: Session = Depends(get_db)):
    """Get status history for an order"""
    return crud.get_status_history(db, order_id)

def _enrich_order(order):
    """Add computed fields to order"""
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    elapsed = (now - order.created_at).total_seconds() / 3600
    remaining = order.sla_hours - elapsed

    result = {
        **order.__dict__,
        'time_remaining_hours': round(remaining, 2),
        'is_breached': remaining <= 0
    }
    return result

def _enrich_orders(orders):
    return [_enrich_order(o) for o in orders]
