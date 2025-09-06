# PTT System Startup Script

Write-Host "Starting PTT System..." -ForegroundColor Green

# Start Backend
Write-Host "Starting Backend on port 8000..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd backend; python test_simple.py"

# Wait a moment for backend to start
Start-Sleep -Seconds 3

# Start Frontend
Write-Host "Starting Frontend on port 3000..." -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd web-frontend; npx vite --host 0.0.0.0 --port 3000"

# Wait a moment for frontend to start
Start-Sleep -Seconds 5

# Test backend
Write-Host "Testing backend..." -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get
    Write-Host "Backend Status: $($response.status)" -ForegroundColor Green
} catch {
    Write-Host "Backend not responding" -ForegroundColor Red
}

# Test frontend
Write-Host "Testing frontend..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:3000" -Method Get
    Write-Host "Frontend Status: $($response.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "Frontend not responding" -ForegroundColor Red
}

Write-Host "PTT System startup complete!" -ForegroundColor Green
Write-Host "Backend: http://localhost:8000" -ForegroundColor Cyan
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor Cyan
