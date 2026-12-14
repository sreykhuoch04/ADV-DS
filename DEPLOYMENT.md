# Khmer Spark-TTS Deployment Guide

Complete step-by-step guide for deploying your fine-tuned Khmer Spark-TTS model locally.

---

## 🎯 Deployment Checklist

Before starting, verify:

- [ ] Windows 10/11 with Docker Desktop installed
- [ ] Docker Desktop is running
- [ ] At least 8 GB RAM available (16 GB recommended)
- [ ] At least 10 GB free disk space
- [ ] Fine-tuned model files in `model/` directory
- [ ] Internet connection (for first-time BiCodec download)

---

## 📋 Step-by-Step Deployment

### Step 1: Verify Project Structure

Open PowerShell and navigate to the project:

```powershell
cd C:\Users\User\Downloads\Khmer-SparkTTS
```

Verify the structure:

```powershell
dir
```

You should see:
```
app/
model/
outputs/
tests/
docker-compose.yml
Dockerfile
requirements.txt
README.md
```

### Step 2: Check Model Files

Verify your fine-tuned model checkpoint:

```powershell
dir model\
```

Required files (must all be present):

```
✓ model.safetensors        (1.88 GB) - Your fine-tuned weights
✓ config.json              - Model configuration
✓ tokenizer.json           - Tokenizer
✓ tokenizer_config.json    - Tokenizer config
✓ vocab.json               - Vocabulary
✓ merges.txt               - BPE merges
✓ special_tokens_map.json  - Special tokens
✓ generation_config.json   - Generation config
✓ added_tokens.json        - Added tokens
```

**Critical:** Ensure `model.safetensors` is 1.88 GB. This is your fine-tuned checkpoint.

### Step 3: Verify Docker Desktop

Check Docker is running:

```powershell
docker --version
docker compose version
```

Expected output:
```
Docker version 24.x.x, build ...
Docker Compose version v2.x.x
```

If Docker is not running:
1. Start Docker Desktop from the Start menu
2. Wait for Docker to finish starting
3. Retry the commands above

### Step 4: Build Docker Image

Build the Docker image (takes ~5-10 minutes):

```powershell
docker compose build
```

You'll see output like:
```
[+] Building 300.5s
 => [internal] load build definition
 => [internal] load .dockerignore
 => [internal] load metadata
 => [1/6] FROM python:3.11-slim
 => [2/6] RUN apt-get update && apt-get install
 => [3/6] COPY requirements.txt
 => [4/6] RUN pip install
 => [5/6] COPY app/ ./app/
 => [6/6] RUN mkdir -p /app/outputs
 => exporting to image
 => => writing image
 => => naming to docker.io/library/khmer-sparktts_khmer-spark-tts
```

If the build fails:
- Check internet connection
- Ensure Docker has sufficient resources
- Check the error message in the output

### Step 5: Start the Container

Start the application:

```powershell
docker compose up -d
```

Output:
```
[+] Running 1/1
 ✓ Container khmer-spark-tts  Started
```

The `-d` flag runs in detached mode (background).

### Step 6: Monitor Startup

Watch the logs to see the model loading:

```powershell
docker compose logs -f
```

You should see:
```
======================================================================
Initializing Khmer Spark-TTS System
======================================================================

Loading fine-tuned Khmer LLM from /app/model
Loading tokenizer...
Loading model (this may take a minute)...
✓ Fine-tuned Khmer LLM loaded successfully
  Model architecture: Qwen2ForCausalLM
  Vocab size: 166000
  Hidden size: 896
  Device: cuda (or cpu)

Loading BiCodec decoder from SparkAudio/BiCodec
✓ BiCodec decoder loaded successfully

======================================================================
✓ All models loaded successfully!
======================================================================

Starting Gradio server on 0.0.0.0:7860
Access the interface at: http://localhost:7860

Running on local URL:  http://0.0.0.0:7860
```

**Note:** The first run will download BiCodec (~500 MB) from HuggingFace. This happens automatically.

Press `Ctrl+C` to stop viewing logs (the container keeps running).

### Step 7: Access the Interface

Open your web browser and navigate to:

```
http://localhost:7860
```

You should see the **Khmer Spark-TTS** web interface!

### Step 8: Test Speech Generation

1. **Enter test text** in the input box:
   ```
   សួស្តី អ្នកទាំងអស់គ្នា ថ្ងៃនេះយើងសាកល្បងម៉ូដែលនិយាយភាសាខ្មែរ។
   ```

2. **Click** "បង្កើតសំឡេង (Generate Speech)"

3. **Wait** for generation (5-30 seconds depending on hardware)

4. **Listen** to the generated audio

5. **Download** the WAV file if desired

### Step 9: Verify Output Files

Generated audio files are saved locally:

```powershell
dir outputs\
```

You should see WAV files like:
```
khmer_speech_20261214_101234.wav
khmer_speech_20261214_101456.wav
```

---

## 🔍 Verification Steps

### Check Container Status

```powershell
docker compose ps
```

Expected output:
```
NAME                  IMAGE                              STATUS
khmer-spark-tts       khmer-sparktts_khmer-spark-tts     Up 5 minutes
```

### Check Container Health

```powershell
docker compose exec khmer-spark-tts python -c "print('Container is healthy')"
```

Expected output:
```
Container is healthy
```

### Run Test Suite

```powershell
docker compose exec khmer-spark-tts python tests/test_inference.py
```

This will run comprehensive tests on:
- Model loading
- Checkpoint verification
- BiCodec loading
- GPU detection
- Khmer text processing
- Full speech generation pipeline

---

## 🎮 Daily Usage

### Starting the Application

```powershell
# From the project directory
docker compose up -d
```

### Accessing the Interface

```
http://localhost:7860
```

### Viewing Logs

```powershell
docker compose logs -f
```

### Stopping the Application

```powershell
docker compose down
```

### Restarting After Changes

```powershell
docker compose restart
```

---

## ⚙️ Configuration Options

### Using GPU (If Available)

If you have an NVIDIA GPU:

1. Install **NVIDIA Container Toolkit**:
   - Follow: https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html

2. Edit `docker-compose.yml` and uncomment GPU section:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

3. Rebuild:

```powershell
docker compose down
docker compose build
docker compose up -d
```

4. Verify GPU is detected:

```powershell
docker compose logs | findstr "GPU"
```

Should show:
```
GPU detected: NVIDIA GeForce RTX ...
```

### Changing Port

If port 7860 is already in use, edit `docker-compose.yml`:

```yaml
ports:
  - "8080:7860"  # Use port 8080 instead
```

Then access at `http://localhost:8080`

### Adjusting Memory Limits

Edit `docker-compose.yml`:

```yaml
deploy:
  resources:
    limits:
      memory: 16G  # Increase for better performance
    reservations:
      memory: 8G
```

### Customizing Generation Parameters

Create a `.env` file:

```env
TEMPERATURE=0.8    # Lower for more consistent speech
TOP_P=0.85
TOP_K=40
```

Then restart:

```powershell
docker compose restart
```

---

## 🐛 Troubleshooting

### Problem: Container won't start

**Check logs:**

```powershell
docker compose logs
```

**Common issues:**
- Port 7860 is in use → Change port in `docker-compose.yml`
- Insufficient memory → Increase Docker memory limit
- Model files missing → Verify `model/` directory

### Problem: "Model not found" error

**Verify model files:**

```powershell
dir model\model.safetensors
```

**Solution:**
- Ensure `model.safetensors` exists and is 1.88 GB
- Check all required files are present
- Verify file permissions

### Problem: BiCodec download fails

**Symptoms:**
```
Failed to load BiCodec decoder
```

**Solution:**
- Check internet connection
- Retry: `docker compose restart`
- If behind proxy, configure Docker proxy settings

### Problem: Generation is very slow

**On CPU:** Generation takes 30-60 seconds per sentence.

**Solutions:**
1. Use GPU if available (see GPU configuration above)
2. Reduce text length
3. Use simpler sentences

**Check if GPU is being used:**

```powershell
docker compose logs | findstr "device"
```

Should show `device: cuda` for GPU or `device: cpu` for CPU.

### Problem: Out of memory

**Symptoms:**
```
RuntimeError: CUDA out of memory
```
or
```
Killed
```

**Solutions:**

1. **Increase Docker memory:**
   - Docker Desktop → Settings → Resources → Memory
   - Set to at least 8 GB (16 GB recommended)

2. **Use CPU instead:**
   Edit `.env`:
   ```env
   DEVICE=cpu
   ```

3. **Reduce batch size/length:**
   Edit `app/config.py`:
   ```python
   MAX_LENGTH = 1024  # Reduce from 2048
   ```

### Problem: Audio quality issues

**Solutions:**

1. **Adjust temperature:**
   - Lower (0.5-0.8) for more consistent speech
   - Higher (1.0-1.5) for more expressive speech

2. **Check sample rate:**
   - Should be 16 kHz
   - Verify with: `dir outputs\*.wav`

3. **Verify model checkpoint:**
   - Ensure using fine-tuned model, not pretrained

### Problem: Can't access http://localhost:7860

**Check container is running:**

```powershell
docker compose ps
```

**Check port mapping:**

```powershell
docker compose port khmer-spark-tts 7860
```

**Check firewall:**
- Windows Firewall may be blocking Docker
- Temporarily disable to test

**Try different browser:**
- Some browsers cache aggressively
- Try Chrome, Edge, or Firefox
- Use incognito/private mode

---

## 🔧 Advanced Operations

### Accessing Container Shell

```powershell
docker compose exec khmer-spark-tts /bin/bash
```

Then inside the container:

```bash
# Check Python version
python --version

# Check installed packages
pip list

# Run Python REPL
python

# Exit
exit
```

### Viewing Resource Usage

```powershell
docker stats khmer-spark-tts
```

Shows real-time CPU, memory, network usage.

### Extracting Files from Container

```powershell
docker compose cp khmer-spark-tts:/app/outputs/khmer_speech_YYYYMMDD_HHMMSS.wav ./
```

### Rebuilding Without Cache

```powershell
docker compose build --no-cache
```

Use this if you encounter persistent issues.

### Cleaning Up Docker

**Remove stopped containers:**

```powershell
docker compose down
```

**Remove images:**

```powershell
docker image ls
docker image rm khmer-sparktts_khmer-spark-tts
```

**Clean all unused Docker data:**

```powershell
docker system prune -a
```

**Warning:** This removes all unused images, containers, networks.

---

## 📊 Performance Expectations

### CPU (Intel i7/AMD Ryzen)
- Load time: 30-60 seconds
- Generation: 30-60 seconds per sentence
- Memory: 4-6 GB

### GPU (NVIDIA GTX 1060 or better)
- Load time: 20-30 seconds
- Generation: 5-15 seconds per sentence
- Memory: 2-4 GB GPU RAM

### GPU (NVIDIA RTX 3060 or better)
- Load time: 10-20 seconds
- Generation: 3-8 seconds per sentence
- Memory: 2-4 GB GPU RAM

---

## 🔐 Security Considerations

### Local Deployment Only

This deployment is designed for **local use only**:
- No authentication
- No HTTPS
- Binds to 0.0.0.0 inside container

**Do NOT expose to the internet without:**
- Adding authentication
- Enabling HTTPS
- Implementing rate limiting
- Securing the Gradio interface

### Model Security

Your fine-tuned model is **read-only** in the container:
- Mounted as a volume (`:ro` flag)
- Cannot be modified from inside container
- Original files remain on host

### Output Security

Generated audio files are saved to `outputs/`:
- Accessible from both host and container
- Not encrypted
- Keep sensitive generated content secure

---

## 📈 Monitoring

### Application Logs

```powershell
# View all logs
docker compose logs

# View last 100 lines
docker compose logs --tail=100

# Follow logs in real-time
docker compose logs -f

# View logs since timestamp
docker compose logs --since=2024-01-01T00:00:00
```

### Health Checks

The container includes automatic health checks:

```powershell
docker inspect --format='{{json .State.Health}}' khmer-spark-tts
```

### Resource Monitoring

```powershell
# Real-time stats
docker stats khmer-spark-tts

# Container processes
docker compose top
```

---

## 🎓 Next Steps

After successful deployment:

1. **Test thoroughly** with various Khmer sentences
2. **Adjust parameters** for optimal quality
3. **Collect feedback** on speech quality
4. **Monitor performance** over time
5. **Consider GPU** if CPU is too slow
6. **Document your findings** for future reference

---

## 📞 Support Checklist

If you encounter issues:

- [ ] Check Docker Desktop is running
- [ ] Verify model files are present and correct size
- [ ] Check logs: `docker compose logs -f`
- [ ] Run tests: `docker compose exec khmer-spark-tts python tests/test_inference.py`
- [ ] Verify port 7860 is not in use
- [ ] Check Docker has sufficient resources (8+ GB RAM)
- [ ] Restart: `docker compose restart`
- [ ] Rebuild: `docker compose down && docker compose build && docker compose up -d`

---

## ✅ Deployment Success Criteria

Your deployment is successful when:

- [x] Container starts without errors
- [x] Models load successfully (see in logs)
- [x] Interface accessible at http://localhost:7860
- [x] Can enter Khmer text
- [x] Speech generation completes successfully
- [x] Audio plays in browser
- [x] WAV files saved to `outputs/`
- [x] Audio quality is acceptable
- [x] No error messages in logs

---

**You're all set! Enjoy your fine-tuned Khmer Spark-TTS system! 🎉🇰🇭**

