# Quick Start Script for Khmer Spark-TTS
# Run this script to build and start the application

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "          Khmer Spark-TTS Docker Deployment" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is running
Write-Host "[1/5] Checking Docker..." -ForegroundColor Yellow
try {
    docker --version | Out-Null
    Write-Host "✓ Docker is installed" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker is not installed or not running" -ForegroundColor Red
    Write-Host "Please install Docker Desktop and ensure it's running" -ForegroundColor Red
    exit 1
}

# Check Docker Compose
Write-Host "[2/5] Checking Docker Compose..." -ForegroundColor Yellow
try {
    docker compose version | Out-Null
    Write-Host "✓ Docker Compose is available" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Compose is not available" -ForegroundColor Red
    exit 1
}

# Verify model files
Write-Host "[3/5] Verifying model files..." -ForegroundColor Yellow
$modelFile = "model\model.safetensors"
if (Test-Path $modelFile) {
    $size = (Get-Item $modelFile).Length / 1GB
    Write-Host "✓ Found model.safetensors ($([math]::Round($size, 2)) GB)" -ForegroundColor Green
} else {
    Write-Host "✗ model.safetensors not found in model/ directory" -ForegroundColor Red
    Write-Host "Please ensure your fine-tuned model is in the model/ directory" -ForegroundColor Red
    exit 1
}

# Build Docker image
Write-Host "[4/5] Building Docker image..." -ForegroundColor Yellow
Write-Host "This may take 5-10 minutes on first run..." -ForegroundColor Gray
docker compose build
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Docker image built successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Docker build failed" -ForegroundColor Red
    exit 1
}

# Start container
Write-Host "[5/5] Starting container..." -ForegroundColor Yellow
docker compose up -d
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Container started successfully" -ForegroundColor Green
} else {
    Write-Host "✗ Failed to start container" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "          ✓ Deployment Successful!" -ForegroundColor Green
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "The application is starting up. This may take 1-2 minutes..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Access the interface at: http://localhost:7860" -ForegroundColor Cyan
Write-Host ""
Write-Host "To view logs:" -ForegroundColor Gray
Write-Host "  docker compose logs -f" -ForegroundColor White
Write-Host ""
Write-Host "To stop the application:" -ForegroundColor Gray
Write-Host "  docker compose down" -ForegroundColor White
Write-Host ""
Write-Host "Opening browser in 10 seconds..." -ForegroundColor Yellow

# Wait and open browser
Start-Sleep -Seconds 10
Start-Process "http://localhost:7860"

Write-Host ""
Write-Host "Enjoy your Khmer Spark-TTS system! 🎙️🇰🇭" -ForegroundColor Green
