# Stop Script for Khmer Spark-TTS

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "          Stopping Khmer Spark-TTS" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Stopping container..." -ForegroundColor Yellow
docker compose down

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✓ Container stopped successfully" -ForegroundColor Green
    Write-Host ""
    Write-Host "To start again, run: .\start.ps1" -ForegroundColor Gray
} else {
    Write-Host "✗ Failed to stop container" -ForegroundColor Red
}
