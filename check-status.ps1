Write-Host "=== PTT System Status Check ===" -ForegroundColor Cyan

# Check Backend
Write-Host "`nChecking Backend (port 8000)..." -ForegroundColor Yellow
try {
    $backend = Invoke-RestMethod -Uri "http://localhost:8000/health" -Method Get -TimeoutSec 5
    Write-Host "✅ Backend: RUNNING - Status: $($backend.status)" -ForegroundColor Green
} catch {
    Write-Host "❌ Backend: NOT RUNNING" -ForegroundColor Red
}

# Check Frontend
Write-Host "`nChecking Frontend (port 3000)..." -ForegroundColor Yellow
try {
    $frontend = Invoke-WebRequest -Uri "http://localhost:3000" -Method Get -TimeoutSec 5
    Write-Host "✅ Frontend: RUNNING - Status: $($frontend.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "❌ Frontend: NOT RUNNING" -ForegroundColor Red
}

# Check processes
Write-Host "`nChecking running processes..." -ForegroundColor Yellow
$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue
$nodeProcesses = Get-Process node -ErrorAction SilentlyContinue

if ($pythonProcesses) {
    Write-Host "✅ Python processes found: $($pythonProcesses.Count)" -ForegroundColor Green
} else {
    Write-Host "❌ No Python processes running" -ForegroundColor Red
}

if ($nodeProcesses) {
    Write-Host "✅ Node processes found: $($nodeProcesses.Count)" -ForegroundColor Green
} else {
    Write-Host "❌ No Node processes running" -ForegroundColor Red
}

Write-Host "`n=== Access URLs ===" -ForegroundColor Cyan
Write-Host "Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "API Docs: http://localhost:8000/docs" -ForegroundColor White
Write-Host "Frontend: http://localhost:3000" -ForegroundColor White
