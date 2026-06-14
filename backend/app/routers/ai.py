from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app import schemas, crud
from app.ai_engine import TATPredictor

router = APIRouter(prefix="/ai", tags=["ai"])

@router.post("/predict")
def run_predictions(
    request: Optional[schemas.PredictRequest] = None,
    background_tasks: BackgroundTasks = None,
    db: Session = Depends(get_db)
):
    """
    Run AI prediction on orders to detect SLA breaches before they happen
    Uses historical stage duration data + current progress
    """
    order_ids = request.order_ids if request else None
    results = crud.run_predictions(db, order_ids)

    return {
        "checked": len(results),
        "predictions": results,
        "message": "AI prediction complete. High-risk orders flagged."
    }

@router.get("/predict/{order_id}")
def predict_single_order(order_id: int, db: Session = Depends(get_db)):
    """Get prediction for single order"""
    order = crud.get_order(db, order_id)
    if not order:
        return {"error": "Order not found"}

    prediction = TATPredictor.predict_breach(db, order)
    return {
        "order_id": order_id,
        "order_number": order.order_number,
        "prediction": prediction
    }

@router.post("/seed")
def seed_data(db: Session = Depends(get_db)):
    """Seed database with demo data"""
    crud.seed_database(db)
    return {"message": "Database seeded with demo data"}
