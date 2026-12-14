# Running Khmer Spark-TTS Without Docker

If Docker build is having issues, you can run the application directly with Python.

## Prerequisites

1. **Python 3.11+** installed
2. **Git** (optional, for installing packages)

## Setup Steps

### 1. Create Virtual Environment (Recommended)

```powershell
# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

**Note:** This will download PyTorch (~2GB) and other dependencies. Takes 5-10 minutes.

### 3. Run the Application

```powershell
python run_local.py
```

### 4. Access the Interface

Open your browser to:
```
http://localhost:7860
```

## What if BiCodec is Not Available?

The application will try to download BiCodec from HuggingFace on first run. If this fails, you have two options:

### Option 1: Install Spark-TTS Package

```powershell
pip install git+https://github.com/SparkAudio/Spark-TTS.git
```

### Option 2: Simplified Demo Mode

Create a demo version that shows the interface without full audio generation (useful for testing the UI).

## Troubleshooting

### "Module not found" errors

```powershell
# Make sure you're in the right directory
cd C:\Users\User\Downloads\Khmer-SparkTTS

# Reinstall requirements
pip install -r requirements.txt
```

### "CUDA not available" warning

This is normal if you don't have an NVIDIA GPU. The app will use CPU (slower but works).

### Out of memory

If you get memory errors:
1. Close other applications
2. Set device to CPU explicitly:

Edit `app/config.py`:
```python
DEVICE = "cpu"  # Force CPU mode
```

## Stop the Application

Press `Ctrl+C` in the terminal where it's running.

## Advantages of Local Run

- ✓ No Docker required
- ✓ Faster startup (no container overhead)
- ✓ Easier debugging
- ✓ Direct access to Python environment

## Back to Docker

Once your network is stable, you can try Docker again:

```powershell
docker compose build
docker compose up -d
```

