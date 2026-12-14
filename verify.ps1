# Verification Script for Khmer Spark-TTS
# Run this before deployment to check everything is ready

Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "          Khmer Spark-TTS Pre-Deployment Verification" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

$allChecks = $true

# Check 1: Docker Desktop
Write-Host "[1/8] Checking Docker Desktop..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "  ✓ Docker installed: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Docker not found or not running" -ForegroundColor Red
    Write-Host "    Action: Install Docker Desktop and ensure it's running" -ForegroundColor Gray
    $allChecks = $false
}

# Check 2: Docker Compose
Write-Host "[2/8] Checking Docker Compose..." -ForegroundColor Yellow
try {
    $composeVersion = docker compose version
    Write-Host "  ✓ Docker Compose available: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Docker Compose not available" -ForegroundColor Red
    $allChecks = $false
}

# Check 3: Model directory
Write-Host "[3/8] Checking model directory..." -ForegroundColor Yellow
if (Test-Path "model") {
    Write-Host "  ✓ model/ directory exists" -ForegroundColor Green
} else {
    Write-Host "  ✗ model/ directory not found" -ForegroundColor Red
    $allChecks = $false
}

# Check 4: Model checkpoint
Write-Host "[4/8] Checking fine-tuned model checkpoint..." -ForegroundColor Yellow
$modelFile = "model\model.safetensors"
if (Test-Path $modelFile) {
    $size = (Get-Item $modelFile).Length
    $sizeGB = [math]::Round($size / 1GB, 2)
    Write-Host "  ✓ model.safetensors found: $sizeGB GB" -ForegroundColor Green
    
    if ($size -lt 1.5GB) {
        Write-Host "    ⚠ Warning: File size seems too small (expected ~1.88 GB)" -ForegroundColor Yellow
    } elseif ($size -gt 2.5GB) {
        Write-Host "    ⚠ Warning: File size seems too large (expected ~1.88 GB)" -ForegroundColor Yellow
    }
} else {
    Write-Host "  ✗ model.safetensors not found" -ForegroundColor Red
    Write-Host "    Action: Ensure your fine-tuned checkpoint is in model/" -ForegroundColor Gray
    $allChecks = $false
}

# Check 5: Required model files
Write-Host "[5/8] Checking required model files..." -ForegroundColor Yellow
$requiredFiles = @(
    "config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "vocab.json",
    "merges.txt"
)

$missingFiles = @()
foreach ($file in $requiredFiles) {
    $path = "model\$file"
    if (Test-Path $path) {
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $file missing" -ForegroundColor Red
        $missingFiles += $file
        $allChecks = $false
    }
}

# Check 6: Application files
Write-Host "[6/8] Checking application files..." -ForegroundColor Yellow
$appFiles = @(
    "app\main.py",
    "app\inference.py",
    "app\model_loader.py",
    "app\config.py"
)

foreach ($file in $appFiles) {
    if (Test-Path $file) {
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $file missing" -ForegroundColor Red
        $allChecks = $false
    }
}

# Check 7: Docker configuration
Write-Host "[7/8] Checking Docker configuration..." -ForegroundColor Yellow
if (Test-Path "Dockerfile") {
    Write-Host "  ✓ Dockerfile present" -ForegroundColor Green
} else {
    Write-Host "  ✗ Dockerfile missing" -ForegroundColor Red
    $allChecks = $false
}

if (Test-Path "docker-compose.yml") {
    Write-Host "  ✓ docker-compose.yml present" -ForegroundColor Green
} else {
    Write-Host "  ✗ docker-compose.yml missing" -ForegroundColor Red
    $allChecks = $false
}

if (Test-Path "requirements.txt") {
    Write-Host "  ✓ requirements.txt present" -ForegroundColor Green
} else {
    Write-Host "  ✗ requirements.txt missing" -ForegroundColor Red
    $allChecks = $false
}

# Check 8: System resources
Write-Host "[8/8] Checking system resources..." -ForegroundColor Yellow

# Check RAM
$totalRAM = (Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory / 1GB
$availableRAM = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB / 1024

Write-Host "  Total RAM: $([math]::Round($totalRAM, 2)) GB" -ForegroundColor Gray
Write-Host "  Available RAM: $([math]::Round($availableRAM, 2)) GB" -ForegroundColor Gray

if ($totalRAM -lt 8) {
    Write-Host "  ⚠ Warning: Less than 8 GB total RAM" -ForegroundColor Yellow
    Write-Host "    Recommendation: Close other applications before starting" -ForegroundColor Gray
} else {
    Write-Host "  ✓ Sufficient RAM available" -ForegroundColor Green
}

# Check disk space
$drive = Get-PSDrive C
$freeSpaceGB = $drive.Free / 1GB

Write-Host "  Free disk space (C:): $([math]::Round($freeSpaceGB, 2)) GB" -ForegroundColor Gray

if ($freeSpaceGB -lt 10) {
    Write-Host "  ⚠ Warning: Less than 10 GB free disk space" -ForegroundColor Yellow
    Write-Host "    Recommendation: Free up disk space before deployment" -ForegroundColor Gray
} else {
    Write-Host "  ✓ Sufficient disk space" -ForegroundColor Green
}

# Check port 7860
Write-Host ""
Write-Host "Checking port 7860..." -ForegroundColor Yellow
$portInUse = $false
try {
    $connections = Get-NetTCPConnection -LocalPort 7860 -ErrorAction SilentlyContinue
    if ($connections) {
        Write-Host "  ⚠ Warning: Port 7860 is already in use" -ForegroundColor Yellow
        Write-Host "    Action: Stop the service using port 7860 or change port in docker-compose.yml" -ForegroundColor Gray
        $portInUse = $true
    } else {
        Write-Host "  ✓ Port 7860 is available" -ForegroundColor Green
    }
} catch {
    Write-Host "  ✓ Port 7860 appears to be available" -ForegroundColor Green
}

# Summary
Write-Host ""
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host "          Verification Summary" -ForegroundColor Cyan
Write-Host "======================================================================" -ForegroundColor Cyan
Write-Host ""

if ($allChecks -and -not $portInUse) {
    Write-Host "✓ All checks passed! Ready to deploy." -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Cyan
    Write-Host "  1. Run: .\start.ps1" -ForegroundColor White
    Write-Host "  2. Wait for models to load (1-2 minutes)" -ForegroundColor White
    Write-Host "  3. Access: http://localhost:7860" -ForegroundColor White
} elseif ($portInUse -and $allChecks) {
    Write-Host "⚠ Ready to deploy, but port 7860 is in use" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Options:" -ForegroundColor Cyan
    Write-Host "  1. Stop service on port 7860" -ForegroundColor White
    Write-Host "  2. Change port in docker-compose.yml" -ForegroundColor White
} else {
    Write-Host "✗ Some checks failed. Please resolve the issues above." -ForegroundColor Red
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Cyan
    Write-Host "  - Docker Desktop not running" -ForegroundColor White
    Write-Host "  - Model files missing or incomplete" -ForegroundColor White
    Write-Host "  - Insufficient system resources" -ForegroundColor White
    Write-Host ""
    Write-Host "Refer to IMPORTANT_NOTES.md for troubleshooting" -ForegroundColor Gray
}

Write-Host ""
