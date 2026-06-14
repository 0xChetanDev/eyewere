from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db
from app.routers import orders, inventory, dashboard, ai
from app import crud

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Powered Eyewear OMS",
    description="Order Management System with AI-driven SLA prediction and inventory management",
    version="1.0.0"
)

# CORS - allow all for demo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers WITH /api prefix
app.include_router(orders.router, prefix="/api")
app.include_router(inventory.router, prefix="/api")
app.include_router(dashboard.router, prefix="/api")
app.include_router(ai.router, prefix="/api")

@app.get("/")
def root():
    return {
        "message": "AI-Powered Eyewear Order Management System",
        "docs": "/docs",
        "modules": ["inventory", "orders", "dashboard", "ai-predictions"]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "eyewear-oms"}

@app.post("/seed")
def seed(db: Session = Depends(get_db)):
    """Seed database with demo data"""
    crud.seed_database(db)
    return {"message": "Database seeded with demo data"}

@app.post("/api/seed")
def seed_api(db: Session = Depends(get_db)):
    """Seed database with demo data (API path)"""
    crud.seed_database(db)
    return {"message": "Database seeded with demo data"}
