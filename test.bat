@echo off
echo === Eyewear OMS Health Check ===
echo.

echo 1. Testing Backend Health...
curl -s http://localhost:8000/health
echo.

echo 2. Testing API Docs (should return 200)...
curl -s -o nul -w "%%{http_code}" http://localhost:8000/docs
echo  /docs
echo.

echo 3. Testing Dashboard Stats API...
curl -s http://localhost:8000/api/dashboard/stats
echo.

echo 4. Seeding Demo Data...
curl -s -X POST http://localhost:8000/seed
echo.

echo === All Tests Complete ===
echo.
echo Frontend: http://localhost:3000
echo API Docs: http://localhost:8000/docs
pause
