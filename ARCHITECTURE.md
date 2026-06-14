# AI-Powered Eyewear OMS - Architecture Note

## What AI Models/APIs We Used and Why

### We Did NOT Use External AI APIs (OpenAI, Claude, etc.)

**Why:**
- **Cost**: $0.01-0.03 per prediction × hundreds of orders = expensive
- **Latency**: 500ms-2s API call vs. <10ms local computation
- **Reliability**: No network dependency, no rate limits
- **Accuracy**: For structured eyewear data with clear SLAs, deterministic heuristics outperform black-box models
- **Privacy**: Prescription data (PHI) never leaves our infrastructure

### What We DID Use: Deterministic Heuristic AI

#### 1. Inventory Matching Algorithm
- **Type**: Rule-based SQL query
- **Logic**: `power_range_min <= MAX(|sphere|) <= power_range_max`
- **Why**: Prescription-to-lens matching is deterministic, not probabilistic
- **SLA Assignment**: 24h if in stock, 72h if needs ordering

#### 2. TAT Prediction Algorithm
- **Type**: Time-series heuristic with historical weighting
- **Formula**: `risk_score = (elapsed_hours / sla_hours) × 100 × complexity_multiplier + rework_penalty`
- **Complexity multipliers**: single_vision=1.0, bifocal=1.2, progressive=1.4
- **Historical data**: Per-stage average durations from `order_history` table
- **Why**: Eyewear fulfillment has predictable stage durations; historical averages are more accurate than neural networks for this domain

#### 3. Breach Alert System
- **Type**: Threshold-based trigger
- **Trigger**: Risk score > 80% → auto-create alert
- **Severity**: >90% = critical, 80-90% = warning
- **Why**: Simple thresholding is instant and interpretable

## Data Flow

```
Order Intake → Inventory AI Check → SLA Assignment → Create Order
     ↓                                              ↓
Dashboard ← Real-time Metrics ← Status Updates ← Team Actions
     ↓                                              ↓
AI Engine ← Historical Data + Current Progress → Predictions → Alerts
```

## Future AI Upgrades (Post-MVP)
1. **XGBoost model**: Train on accumulated order history for non-linear predictions
2. **Demand forecasting**: Predict inventory needs based on order patterns
3. **OCR integration**: Parse prescription images using Tesseract or cloud vision
4. **NLP for delays**: Classify delay reasons to identify systemic issues
