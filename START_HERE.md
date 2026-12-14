# 🚀 START HERE - Run Your Khmer TTS Web Application

## ⚡ Quick Commands to Run the Web App

Open PowerShell and run these commands one by one:

### 1. Navigate to Project
```powershell
cd C:\Users\User\Downloads\Khmer-SparkTTS
```

### 2. Install Dependencies (Takes 3-5 minutes)
```powershell
pip install torch transformers accelerate safetensors soundfile librosa gradio scipy tqdm huggingface-hub sentencepiece --user
```

### 3. Run the Application
```powershell
python run_local.py
```

### 4. Open Browser
Once you see "Running on local URL: http://0.0.0.0:7860", open your browser to:
```
http://localhost:7860
```

---

## 🎯 That's It!

Your Khmer TTS web interface will be running!

### What to Expect:

1. **First run**: Models will load (1-2 minutes)
2. **BiCodec download**: First time only (~500 MB)
3. **Interface loads**: You'll see the Khmer TTS interface
4. **Test it**: Enter Khmer text and generate speech!

---

## 🛑 To Stop

Press `Ctrl+C` in the PowerShell window

---

## 📝 Test Example

Enter this Khmer text:
```
សួស្តី អ្នកទាំងអស់គ្នា ថ្ងៃនេះយើងសាកល្បងម៉ូដែលនិយាយភាសាខ្មែរ។
```

Click "Generate Speech" and wait 10-30 seconds!

---

## ⚠️ Troubleshooting

### "Module not found"
```powershell
pip install -r requirements.txt --user
```

### "CUDA not available"
This is normal if you don't have NVIDIA GPU. The app works on CPU (just slower).

### "BiCodec download fails"
Make sure you have internet connection. The app downloads BiCodec (~500 MB) on first run.

---

## 🎉 Docker Alternative (If Python doesn't work)

If Python approach has issues, try Docker:

```powershell
# Fix Docker requirements first
docker compose build

# Start
docker compose up -d

# View logs
docker compose logs -f

# Access: http://localhost:7860
```

---

**Your fine-tuned Khmer Spark-TTS model is ready to use! 🎙️🇰🇭**
