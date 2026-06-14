from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app import schemas, crud

router = APIRouter(prefix="/inventory", tags=["inventory"])

@router.post("/check", response_model=schemas.InventoryCheckResponse)
def check_inventory(check_data: schemas.InventoryCheckRequest, db: Session = Depends(get_db)):
    """AI-powered inventory check - returns SLA based on stock availability"""
    return crud.check_inventory(db, check_data)

@router.get("/", response_model=List[dict])
def get_inventory(db: Session = Depends(get_db)):
    """Get all inventory items"""
    items = crud.get_inventory(db)
    return [{"id": i.id, "lens_type": i.lens_type, "lens_index": i.lens_index, 
             "coating": i.coating, "power_range": f"{i.power_range_min} to {i.power_range_max}",
             "quantity": i.quantity} for i in items]
