#!/bin/bash
# Test script for Eyewear OMS

echo "=== Eyewear OMS Health Check ==="
echo ""

echo "1. Testing Backend Health..."
curl -s http://localhost:8000/health | jq . 2>/dev/null || curl -s http://localhost:8000/health
echo ""

echo "2. Testing API Docs..."
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/docs
echo " /docs"
echo ""

echo "3. Testing Dashboard Stats API..."
curl -s http://localhost:8000/api/dashboard/stats | jq . 2>/dev/null || curl -s http://localhost:8000/api/dashboard/stats
echo ""

echo "4. Testing Inventory API..."
curl -s http://localhost:8000/api/inventory/ | jq . 2>/dev/null || curl -s http://localhost:8000/api/inventory/
echo ""

echo "5. Testing Orders API..."
curl -s http://localhost:8000/api/orders/ | jq . 2>/dev/null || curl -s http://localhost:8000/api/orders/
echo ""

echo "6. Testing AI Predict API..."
curl -s -X POST http://localhost:8000/api/predict | jq . 2>/dev/null || curl -s -X POST http://localhost:8000/api/predict
echo ""

echo "7. Seeding Demo Data..."
curl -s -X POST http://localhost:8000/seed | jq . 2>/dev/null || curl -s -X POST http://localhost:8000/seed
echo ""

echo "=== All Tests Complete ==="
echo ""
echo "Frontend: http://localhost:3000"
echo "API Docs: http://localhost:8000/docs"
echo ""
