# ⚡ Quick Start Guide - Khmer Spark-TTS

Get your fine-tuned Khmer TTS running in 5 minutes!

---

## 🚀 TL;DR - Fastest Path to Running

```powershell
# 1. Verify everything is ready
.\verify.ps1

# 2. Build and start
.\start.ps1

# 3. Wait 1-2 minutes, then open:
# http://localhost:7860
```

That's it! 🎉

---

## 📋 Before You Start

**Check you have:**
- ✅ Windows 10/11
- ✅ Docker Desktop (running)
- ✅ 8+ GB RAM
- ✅ 10+ GB disk space
- ✅ Your fine-tuned model in `model/` folder

**30 seconds check:**
```powershell
.\verify.ps1
```

---

## 🎯 Step-by-Step (First Time)

### 1️⃣ Open PowerShell in Project Directory

```powershell
cd C:\Users\User\Downloads\Khmer-SparkTTS
```

### 2️⃣ Verify Setup

```powershell
.\verify.ps1
```

**Expected:** All checks pass ✓

### 3️⃣ Build & Start

```powershell
.\start.ps1
```

**What happens:**
- Builds Docker image (~5-10 min)
- Downloads dependencies
- Starts container
- Opens browser automatically

### 4️⃣ Use the Interface

**In your browser at http://localhost:7860:**

1. Enter Khmer text or click an example
2. Click **"បង្កើតសំឡេង (Generate Speech)"**
3. Wait 5-30 seconds
4. Listen to the audio!
5. Download if you like it

---

## 🎨 Try These Examples

**Copy and paste into the interface:**

### Example 1: Simple Greeting
```
សួស្តី អ្នកទាំងអស់គ្នា
```

### Example 2: Longer Sentence
```
ប្រទេសកម្ពុជាមានប្រវត្តិសាស្រ្តយូរលង់ និងវប្បធម៌ដ៏សម្បូរបែប
```

### Example 3: Technical
```
បច្ចេកវិទ្យាថ្មីៗកំពុងផ្លាស់ប្តូរពិភពលោករបស់យើង
```

---

## ⚙️ Adjust Settings (Optional)

**For better results, expand "Advanced Settings":**

### For More Consistent Speech
- Temperature: **0.7**
- Top-P: **0.85**
- Top-K: **30**

### For More Expressive Speech
- Temperature: **1.2**
- Top-P: **0.95**
- Top-K: **70**

### Default (Balanced)
- Temperature: **1.0**
- Top-P: **0.9**
- Top-K: **50**

---

## 🛑 Stop the Application

```powershell
.\stop.ps1
```

or

```powershell
docker compose down
```

---

## 🔄 Daily Usage

### Starting
```powershell
docker compose up -d
```

### Stopping
```powershell
docker compose down
```

### Restarting
```powershell
docker compose restart
```

### View Logs
```powershell
docker compose logs -f
```
Press `Ctrl+C` to exit logs

---

## 📂 Find Your Generated Audio

**Location:** `C:\Users\User\Downloads\Khmer-SparkTTS\outputs\`

**Format:** `khmer_speech_YYYYMMDD_HHMMSS.wav`

**Can also download directly from the web interface!**

---

## ❓ Quick Troubleshooting

### "Port 7860 already in use"

**Fix:** Use a different port

Edit `docker-compose.yml`:
```yaml
ports:
  - "8080:7860"  # Change to 8080
```

Then access at `http://localhost:8080`

### "Container won't start"

**Check logs:**
```powershell
docker compose logs
```

**Common fixes:**
- Ensure Docker Desktop is running
- Restart Docker Desktop
- Run `.\verify.ps1` to check setup

### "Generation is slow"

**Expected on CPU:** 30-60 seconds per sentence

**Speed it up:**
1. Use GPU (see DEPLOYMENT.md)
2. Use shorter sentences
3. Close other applications

### "No audio output"

**Check:**
1. BiCodec downloaded successfully (check logs)
2. Internet connection available (first run)
3. Model files are correct

**View logs:**
```powershell
docker compose logs | Select-String -Pattern "BiCodec"
```

### "Model not found"

**Verify:**
```powershell
dir model\model.safetensors
```

**Should be ~1.88 GB**

If missing, ensure your fine-tuned checkpoint is in the `model/` directory.

---

## 🎓 Next Steps

After basic usage works:

1. **Experiment with settings** to find the best quality
2. **Test various Khmer sentences** to evaluate performance
3. **Consider GPU setup** for faster generation (see DEPLOYMENT.md)
4. **Read ARCHITECTURE.md** to understand how it works
5. **Check IMPORTANT_NOTES.md** for details and tips

---

## 📞 Get Help

**Check these in order:**

1. **QUICKSTART.md** (this file) - Basic usage
2. **IMPORTANT_NOTES.md** - Common issues and tips
3. **DEPLOYMENT.md** - Detailed deployment guide
4. **ARCHITECTURE.md** - Technical details
5. **Logs** - `docker compose logs -f`

---

## ✅ Success Checklist

Your setup is working when:

- [ ] `.\verify.ps1` passes all checks
- [ ] `.\start.ps1` completes without errors
- [ ] Can access http://localhost:7860
- [ ] Can see the Khmer TTS interface
- [ ] Can enter Khmer text
- [ ] Can generate speech successfully
- [ ] Can hear the audio in browser
- [ ] Can download the WAV file
- [ ] Files appear in `outputs/` directory

---

## 💡 Pro Tips

### Tip 1: Use Examples
Click the example sentences instead of typing - faster and guaranteed to work!

### Tip 2: Monitor First Run
On first run, watch the logs to see BiCodec download:
```powershell
docker compose logs -f
```

### Tip 3: Keep Model Safe
Your `model/` directory is mounted read-only - the container can't modify it!

### Tip 4: Clear Old Audio
Periodically clean up `outputs/` directory:
```powershell
Remove-Item outputs\*.wav
```

### Tip 5: Bookmark the Interface
Add http://localhost:7860 to your browser bookmarks!

---

## 🎉 You're Ready!

**Run this now:**
```powershell
.\start.ps1
```

**Then visit:**
```
http://localhost:7860
```

**Generate your first Khmer speech! 🎙️🇰🇭**

---

## 📊 Expected Performance

| Action | Time |
|--------|------|
| First build | 5-10 min |
| Container start | 1-2 min |
| Model loading | 30-60 sec |
| Speech generation (CPU) | 30-60 sec |
| Speech generation (GPU) | 5-15 sec |

**Note:** Times are approximate and depend on your hardware.

---

**Questions? Check IMPORTANT_NOTES.md or DEPLOYMENT.md for details!**

