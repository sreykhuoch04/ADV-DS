# 🔧 BiCodec Audio Generation Fix

## ❌ Current Problem

Your Khmer Spark-TTS model loads successfully, but **no audio is generated** because BiCodec decoder is not installed.

### What You See:
- ✅ Model loads (1.89 GB)
- ✅ Web interface works
- ✅ Text input accepted
- ❌ **No audio output** - Running in "Demo Mode"

---

## 🎯 Why No Voice?

**Spark-TTS has 3 steps:**

1. **Text Input** → Your Khmer text
2. **LLM (Your Model)** → Converts text to BiCodec tokens ✅ **WORKING**
3. **BiCodec Decoder** → Converts tokens to audio WAV ❌ **MISSING**

**BiCodec** is a separate audio decoder that converts the LLM's output tokens into actual sound waves.

---

## ✅ Solution: Install BiCodec

### Option 1: Rebuild Docker (Recommended)

```powershell
cd C:\Users\User\Downloads\Khmer-SparkTTS

# Stop current container
docker compose down

# Rebuild with BiCodec
docker compose build --no-cache

# Start
docker compose up -d

# Check logs
docker compose logs -f
```

**What happens:**
- Downloads `spark-tts-lib` package (includes BiCodec)
- Downloads BiCodec model from HuggingFace (~500 MB)
- Integrates BiCodec with your Khmer model
- Audio generation will work! 🎉

---

### Option 2: Run Without Docker (Faster Testing)

```powershell
cd C:\Users\User\Downloads\Khmer-SparkTTS

# Install dependencies
pip install torch transformers accelerate safetensors soundfile librosa gradio scipy tqdm huggingface-hub sentencepiece spark-tts-lib --user

# Run locally
python run_local.py
```

Access: http://localhost:7860

---

## 📦 What Was Fixed

### 1. Updated `requirements.txt`
**Before:**
```
git+https://github.com/SparkAudio/Spark-TTS.git  # ❌ Doesn't work
```

**After:**
```
spark-tts-lib>=0.2.0  # ✅ Official PyPI package
```

### 2. Updated `app/model_loader.py`
Added proper BiCodec loading:
- Try `spark_tts_lib.models.audio_tokenizer.BiCodecTokenizer` (preferred)
- Fallback to HuggingFace `AutoModel.from_pretrained("SparkAudio/BiCodec")`
- Demo mode if BiCodec unavailable

### 3. Updated `app/inference.py`
Added support for two BiCodec methods:
- `detokenize()` - for BiCodecTokenizer from spark_tts_lib
- `decode()` - for direct BiCodec model from HuggingFace

---

## 🔍 How to Verify It Works

After rebuilding Docker:

1. **Check logs:**
   ```powershell
   docker compose logs -f
   ```

   **Look for:**
   ```
   ✓ Fine-tuned Khmer LLM loaded successfully
   ✓ BiCodec decoder loaded successfully
   Running on local URL: http://0.0.0.0:7860
   ```

2. **Test in browser:**
   - Go to http://localhost:7860
   - Enter Khmer text: `សួស្តី`
   - Click "Generate Speech"
   - **You should see audio player with waveform!** 🎵

---

## 🐛 If Still No Audio

### Check 1: BiCodec Downloaded?
```powershell
docker compose logs -f | Select-String "BiCodec"
```

**Expected:** `✓ BiCodec decoder loaded successfully`

### Check 2: Errors in logs?
```powershell
docker compose logs -f | Select-String "error"
```

### Check 3: Internet connection?
BiCodec needs to download from HuggingFace on first run (~500 MB).

---

## 📊 Expected Build Time

- **Docker build:** 15-20 minutes (downloads PyTorch, BiCodec, etc.)
- **First run:** 2-3 minutes (downloads BiCodec model)
- **Subsequent runs:** Instant (cached)

---

## 🎉 Success Indicators

When everything works:

```
✓ Your fine-tuned Khmer Spark-TTS model is loaded! (1.89 GB)
✓ Model architecture: Qwen2ForCausalLM
✓ Vocab size: 166,000
✓ BiCodec decoder loaded successfully
✓ Running on http://localhost:7860
```

**Audio generation:**
- Text input → LLM generates tokens → BiCodec creates audio → You hear Khmer speech! 🇰🇭🎙️

---

## 📂 Repository

Pushed to: https://github.com/sreykhuoch04/ADV-DS/tree/khmer-tts

**Files updated:**
- `requirements.txt` - Added `spark-tts-lib>=0.2.0`
- `app/model_loader.py` - BiCodec loading logic
- `app/inference.py` - Audio decoding support
- `BICODEC_FIX.md` - This guide

---

## 🚀 Next Steps

1. **Rebuild Docker** with new BiCodec integration
2. **Test audio generation** with Khmer text
3. **Enjoy your working TTS system!** 🎉

Need help? Check the logs and status messages - they explain what's happening.
