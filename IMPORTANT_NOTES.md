# Important Notes for Khmer Spark-TTS Deployment

## ⚠️ Critical Information

### 1. BiCodec Decoder Requirement

**What is BiCodec?**
- BiCodec is the audio decoder component of Spark-TTS
- It converts the LLM-generated tokens into actual audio waveforms
- It's a separate model from your fine-tuned Khmer LLM

**How it works:**
```
Your Fine-Tuned LLM → BiCodec Tokens → BiCodec Decoder → Audio
  (Khmer Model)        (32 global +      (Audio Model)      (16kHz WAV)
                        semantic)
```

**Current Implementation:**
The code attempts to load BiCodec from HuggingFace using:
```python
BICODEC_MODEL_ID = "SparkAudio/BiCodec"
```

**First Run Behavior:**
- On first startup, the container will download BiCodec (~500 MB) from HuggingFace
- This requires internet connection
- The download happens automatically
- Cached for subsequent runs

**If BiCodec Download Fails:**

You have two options:

**Option A: Use Official Spark-TTS Package (Recommended)**

Install the official Spark-TTS package which includes BiCodec:

1. Update `requirements.txt` to add:
```
git+https://github.com/SparkAudio/Spark-TTS.git
```

2. Update `app/model_loader.py` to use Spark-TTS BiCodec:
```python
from sparktts.models.audio_tokenizer import BiCodec
```

3. Rebuild the Docker image

**Option B: Provide BiCodec Manually**

If you have BiCodec files locally:

1. Create `model/BiCodec/` directory
2. Place BiCodec model files there
3. Update `config.py`:
```python
BICODEC_MODEL_ID = "/app/model/BiCodec"
```

---

### 2. Model Checkpoint Verification

**YOUR FINE-TUNED MODEL:**
- Located in: `model/model.safetensors`
- Size: 1.88 GB
- Architecture: Qwen2ForCausalLM
- Fine-tuned for: Khmer TTS

**NEVER load the original pretrained model instead!**

The code explicitly loads from `MODEL_PATH=/app/model` which is YOUR checkpoint.

**Verification:**
Check `config.json` contains:
```json
{
  "model_name": "Spark-TTS-0.5B/LLM",
  "unsloth_version": "2026.12.5",
  "vocab_size": 166000
}
```

---

### 3. First-Time Setup Requirements

**What happens on first run:**

1. **Docker build** (~5-10 minutes)
   - Downloads Python base image
   - Installs system dependencies
   - Installs PyTorch and transformers
   - Installs audio libraries

2. **Container start** (~30-60 seconds)
   - Mounts your fine-tuned model
   - Loads model into memory (1.88 GB)
   - Downloads BiCodec if not cached (~500 MB)
   - Initializes Gradio server

3. **First generation** (~30-60 seconds)
   - Model warmup
   - Token generation
   - Audio decoding

**Total first-time setup: ~15-20 minutes**

**Subsequent runs: ~1-2 minutes**

---

### 4. GPU vs CPU Performance

**CPU Mode (Default if no GPU):**
- Model loading: 30-60 seconds
- Speech generation: 30-60 seconds per sentence
- Memory: 4-6 GB RAM
- **Recommended for:** Testing, short sentences

**GPU Mode (NVIDIA GPU):**
- Model loading: 10-30 seconds
- Speech generation: 3-10 seconds per sentence
- Memory: 2-4 GB GPU RAM
- **Recommended for:** Production, batch generation

**To enable GPU:**
1. Install NVIDIA Docker runtime
2. Uncomment GPU section in `docker-compose.yml`
3. Rebuild and restart

---

### 5. Memory Requirements

**Minimum:**
- 8 GB RAM (CPU mode)
- 4 GB GPU RAM (GPU mode)

**Recommended:**
- 16 GB RAM (CPU mode)
- 6+ GB GPU RAM (GPU mode)

**Docker Desktop Settings:**
- Go to: Settings → Resources → Memory
- Allocate at least 8 GB to Docker
- 16 GB recommended for best performance

**If you get OOM (Out of Memory) errors:**
1. Increase Docker memory limit
2. Switch to CPU mode (uses less memory)
3. Close other applications
4. Reduce `MAX_LENGTH` in config

---

### 6. Volume Mounts Explained

**Why volumes?**
- Keeps model (1.88 GB) outside Docker image
- Faster rebuilds
- Persists generated audio
- Protects your fine-tuned checkpoint

**Mounted directories:**

```yaml
volumes:
  - ./model:/app/model:ro        # Read-only: Your fine-tuned model
  - ./outputs:/app/outputs        # Read-write: Generated audio
```

**Benefits:**
- Model stays on host (safe)
- Can delete/rebuild container without losing model
- Outputs persist across restarts
- Easy access to generated files

---

### 7. Network and Ports

**Default configuration:**
- Container: `0.0.0.0:7860`
- Host: `localhost:7860`

**Port already in use?**
Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:7860"  # Use different host port
```

Then access at `http://localhost:8080`

**Firewall issues:**
- Windows Firewall may block Docker
- Allow Docker Desktop in firewall settings
- Or temporarily disable firewall to test

---

### 8. Security Considerations

**This deployment is for LOCAL USE ONLY:**

❌ **DO NOT:**
- Expose to the internet without authentication
- Use in production without security review
- Share the endpoint publicly
- Store sensitive data in generated speech

✅ **DO:**
- Keep it on localhost
- Use within trusted network only
- Implement authentication if needed
- Secure your fine-tuned model checkpoint

---

### 9. Troubleshooting Quick Reference

| Issue | Quick Fix |
|-------|-----------|
| Container won't start | Check logs: `docker compose logs` |
| Model not found | Verify `model/model.safetensors` exists |
| BiCodec download fails | Check internet, wait and retry |
| Slow generation | Use GPU or reduce text length |
| Out of memory | Increase Docker RAM or use CPU |
| Port conflict | Change port in docker-compose.yml |
| No audio output | Check BiCodec loaded successfully |

---

### 10. Expected Behavior

**✓ Normal behavior:**
- First run takes 15-20 minutes
- Model loading shows progress in logs
- BiCodec downloads automatically
- Generation takes 5-60 seconds depending on hardware
- Audio files appear in `outputs/`

**⚠️ Needs attention:**
- "Model not found" errors
- BiCodec download failures
- Persistent OOM errors
- No audio output after generation

**✗ Critical issues:**
- Container crashes immediately
- Python errors during model loading
- Corrupted model checkpoint

---

### 11. Performance Optimization

**For faster generation:**

1. **Use GPU** (10x faster)
2. **Reduce temperature** (0.7-0.9) for more deterministic output
3. **Shorter sentences** (split long text)
4. **Optimize Docker** (allocate more resources)

**For better quality:**

1. **Adjust temperature** (0.8-1.2)
2. **Tune top-p and top-k** sampling
3. **Use reference audio** for voice cloning (when implemented)
4. **Experiment with different generation params**

---

### 12. Data Flow

Understanding how everything connects:

```
User Input (Khmer Text)
         ↓
Gradio Interface (main.py)
         ↓
Inference Engine (inference.py)
         ↓
Fine-Tuned LLM (model.safetensors)
         ↓
BiCodec Tokens (global + semantic)
         ↓
BiCodec Decoder (from HuggingFace)
         ↓
Audio Waveform (16kHz PCM)
         ↓
WAV File (outputs/)
         ↓
User Download/Playback
```

---

### 13. File Sizes

**Large files in your project:**

- `model/model.safetensors`: 1.88 GB (your fine-tuned checkpoint)
- BiCodec (cached): ~500 MB (downloads on first run)
- Docker image: ~3-4 GB (after build)
- Generated audio: ~200-500 KB per file (depends on length)

**Total disk space needed: ~8-10 GB**

---

### 14. Backup Recommendations

**What to backup:**

✅ **Essential:**
- `model/` directory (your fine-tuned checkpoint)
- `app/` directory (your code)
- `docker-compose.yml` and `Dockerfile`
- Generated audio you want to keep

❌ **Don't backup:**
- Docker images (can rebuild)
- BiCodec cache (will re-download)
- Python cache (`__pycache__`)
- Temporary files

---

### 15. Future Enhancements

**Potential improvements:**

1. **Voice cloning** from reference audio
2. **Batch processing** for multiple texts
3. **API endpoint** for programmatic access
4. **Speaker controls** (pitch, speed, emotion)
5. **Multi-speaker** support
6. **Pronunciation dictionary** for Khmer
7. **Audio post-processing** (noise reduction, normalization)
8. **Model quantization** for faster inference

---

### 16. Contact and Resources

**Official Spark-TTS:**
- GitHub: https://github.com/SparkAudio/Spark-TTS
- Paper: https://arxiv.org/abs/2503.01710

**Docker Documentation:**
- Docker Desktop: https://docs.docker.com/desktop/
- Docker Compose: https://docs.docker.com/compose/

**Gradio Documentation:**
- Official Docs: https://www.gradio.app/docs

**PyTorch Documentation:**
- Official Docs: https://pytorch.org/docs/

---

## 📋 Pre-Flight Checklist

Before starting deployment, verify:

- [ ] Docker Desktop installed and running
- [ ] At least 8 GB RAM available
- [ ] At least 10 GB free disk space
- [ ] Internet connection available (for first run)
- [ ] `model/model.safetensors` exists (1.88 GB)
- [ ] All model config files present
- [ ] PowerShell available (Windows)
- [ ] No other service on port 7860

---

## 🎯 Success Criteria

Your deployment is successful when:

- [ ] Container starts without errors
- [ ] Models load (check logs)
- [ ] Interface accessible at http://localhost:7860
- [ ] Can input Khmer text
- [ ] Speech generates successfully
- [ ] Audio plays in browser
- [ ] WAV files save to `outputs/`
- [ ] No errors in logs

---

**Keep this document handy during deployment!**

Refer to `README.md` for general information and `DEPLOYMENT.md` for step-by-step instructions.

