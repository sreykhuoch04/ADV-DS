# Khmer Spark-TTS 🎙️

**Fine-Tuned Khmer Text-to-Speech System** powered by Spark-TTS 0.5B with Docker deployment.

This is a complete local deployment of your fine-tuned Khmer Spark-TTS model, running in Docker with a Gradio web interface.

---

## 📋 System Overview

```
Khmer Text → Fine-Tuned LLM → BiCodec Tokens → BiCodec Decoder → Khmer Speech
   (Input)    (Qwen2-0.5B)    (32 global +      (Audio Model)      (16kHz WAV)
                                semantic)
```

**Components:**
- **Fine-Tuned Khmer LLM**: Your custom Qwen2-0.5B model (1.88 GB)
- **BiCodec Decoder**: Original Spark-TTS audio decoder
- **Gradio UI**: Modern web interface for speech generation
- **Docker**: Containerized deployment with GPU support

---

## 🗂️ Project Structure

```
Khmer-SparkTTS/
│
├── app/                          # Application source code
│   ├── __init__.py
│   ├── main.py                   # Gradio web interface
│   ├── inference.py              # TTS inference engine
│   ├── model_loader.py           # Model loading utilities
│   └── config.py                 # Configuration settings
│
├── model/                        # Fine-tuned model checkpoint (1.88 GB)
│   ├── model.safetensors        # Fine-tuned weights ⚠️ DO NOT MODIFY
│   ├── config.json              # Model configuration
│   ├── tokenizer.json           # Tokenizer
│   ├── vocab.json               # Vocabulary
│   └── ...                      # Other checkpoint files
│
├── outputs/                      # Generated audio files
│
├── tests/                        # Test suite
│   └── test_inference.py
│
├── Dockerfile                    # Docker image definition
├── docker-compose.yml            # Docker Compose configuration
├── requirements.txt              # Python dependencies
├── .env.example                 # Environment template
└── README.md                    # This file
```

---

## 🚀 Quick Start

### Prerequisites

- **Windows 10/11**
- **Docker Desktop** (installed and running)
- **At least 8 GB RAM** (16 GB recommended)
- **10 GB free disk space**
- **Optional: NVIDIA GPU** with Docker GPU support

### Step 1: Verify Model Files

Ensure your fine-tuned model is in the `model/` directory:

```powershell
dir model\
```

Required files:
- ✓ `model.safetensors` (1.88 GB)
- ✓ `config.json`
- ✓ `tokenizer.json`
- ✓ `tokenizer_config.json`
- ✓ `vocab.json`
- ✓ `merges.txt`

### Step 2: Build Docker Image

```powershell
docker compose build
```

This will:
- Create a Python 3.11 environment
- Install PyTorch, Transformers, and dependencies
- Set up the Gradio application
- Takes ~5-10 minutes

### Step 3: Start the Container

```powershell
docker compose up -d
```

The application will:
1. Load your fine-tuned Khmer LLM (from `model/`)
2. Download and load BiCodec decoder (from HuggingFace)
3. Start Gradio server on port 7860

### Step 4: Access the Interface

Open your browser and navigate to:

```
http://localhost:7860
```

You should see the **Khmer Spark-TTS** interface! 🎉

---

## 📱 Using the Interface

### Basic Usage

1. **Enter Khmer Text**: Type or paste Khmer text into the input box
2. **Click "បង្កើតសំឡេង (Generate Speech)"**: Wait for generation (5-30 seconds)
3. **Listen**: Play the generated audio in the browser
4. **Download**: Save the WAV file to your computer

### Example Sentences

The interface includes pre-loaded examples:
- "សួស្តី អ្នកទាំងអស់គ្នា ថ្ងៃនេះយើងសាកល្បងម៉ូដែលនិយាយភាសាខ្មែរ។"
- "ប្រទេសកម្ពុជាមានប្រវត្តិសាស្រ្តយូរលង់ និងវប្បធម៌ដ៏សម្បូរបែប។"
- "បច្ចេកវិទ្យាថ្មីៗកំពុងផ្លាស់ប្តូរពិភពលោករបស់យើង។"

### Advanced Settings

Expand the **Advanced Settings** section to adjust:

- **Temperature** (0.1 - 2.0): Controls randomness/creativity
  - Lower = more conservative and consistent
  - Higher = more varied and expressive
  
- **Top-P** (0.1 - 1.0): Nucleus sampling threshold
  - Lower = more focused
  - Higher = more diverse
  
- **Top-K** (1 - 100): Limits token selection
  - Lower = more deterministic
  - Higher = more variety

---

## 🛠️ Docker Commands

### View Logs

```powershell
docker compose logs -f
```

Press `Ctrl+C` to stop viewing logs.

### Check Container Status

```powershell
docker compose ps
```

### Stop the Application

```powershell
docker compose down
```

### Restart the Application

```powershell
docker compose restart
```

### Rebuild After Changes

```powershell
docker compose down
docker compose build
docker compose up -d
```

### Access Container Shell

```powershell
docker compose exec khmer-spark-tts /bin/bash
```

---

## ⚙️ Configuration

### Environment Variables

Copy `.env.example` to `.env` and customize:

```env
# Device configuration
DEVICE=auto          # Options: auto, cuda, cpu

# Generation parameters
TEMPERATURE=1.0
TOP_P=0.9
TOP_K=50

# Server configuration
HOST=0.0.0.0
PORT=7860
```

### GPU Support

If you have an NVIDIA GPU:

1. Install **NVIDIA Docker Runtime**
2. Edit `docker-compose.yml` and uncomment:

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          count: 1
          capabilities: [gpu]
```

3. Rebuild and restart

---

## 🧪 Testing

Run the test suite to verify everything works:

```powershell
# Inside the container
docker compose exec khmer-spark-tts python -m pytest tests/test_inference.py -v

# Or run directly
python tests/test_inference.py
```

Tests verify:
1. ✓ Model directory exists
2. ✓ Checkpoint files are present
3. ✓ Fine-tuned model loads successfully
4. ✓ BiCodec decoder loads
5. ✓ GPU detection
6. ✓ Khmer text processing
7. ✓ Speech generation pipeline
8. ✓ Output directory is writable

---

## 📊 Model Information

### Fine-Tuned Khmer LLM

- **Base Model**: Qwen2ForCausalLM (Spark-TTS-0.5B)
- **Architecture**: Transformer decoder
- **Parameters**: 500M (0.5B)
- **Vocab Size**: 166,000 tokens
- **Hidden Size**: 896
- **Layers**: 24
- **Attention Heads**: 14
- **Max Context**: 32,768 tokens
- **Fine-Tuned For**: Khmer text-to-speech

### BiCodec Decoder

- **Sample Rate**: 16 kHz
- **Global Tokens**: 32 (speaker identity)
- **Semantic Tokens**: Variable (content)
- **Token Rate**: 50 Hz
- **Architecture**: Neural audio codec

---

## 🗃️ Output Files

Generated audio files are saved to:

```
outputs/
└── khmer_speech_YYYYMMDD_HHMMSS.wav
```

**Format:**
- 16 kHz sample rate
- 16-bit PCM
- Mono channel
- WAV format

Files are accessible both:
- In the browser (play/download)
- On your host machine (`./outputs/`)

---

## 🐛 Troubleshooting

### Container won't start

```powershell
# Check logs
docker compose logs

# Verify model files
dir model\model.safetensors
```

### "Model not found" error

Verify `model/` directory contains all checkpoint files:
- `model.safetensors` (1.88 GB) is critical

### BiCodec download fails

The first run downloads BiCodec (~500 MB) from HuggingFace.
- Requires internet connection
- Downloads to container cache

### Slow generation on CPU

CPU generation takes 30-60 seconds per sentence.
- Consider using GPU if available
- Reduce text length
- Lower `max_new_tokens`

### Out of memory

If you see OOM errors:
1. Increase Docker memory limit (Docker Desktop → Settings → Resources)
2. Reduce `max_new_tokens` in config
3. Use CPU instead of GPU for smaller memory footprint

### Port 7860 already in use

Change the port in `docker-compose.yml`:

```yaml
ports:
  - "8080:7860"  # Use port 8080 instead
```

Then access at `http://localhost:8080`

---

## 🔧 Development

### Modify the Code

1. Edit files in `app/`
2. Restart container:

```powershell
docker compose restart
```

For major changes:

```powershell
docker compose down
docker compose build
docker compose up -d
```

### Add Python Packages

1. Add to `requirements.txt`
2. Rebuild:

```powershell
docker compose build
```

### Debug Mode

Add to `docker-compose.yml`:

```yaml
environment:
  - LOG_LEVEL=DEBUG
```

---

## 📝 Notes

### Important Warnings

⚠️ **DO NOT** modify or delete `model/model.safetensors` - this is your fine-tuned checkpoint

⚠️ **DO NOT** copy the model into the Docker image (uses volumes instead)

⚠️ **GPU required** for real-time generation (CPU works but is slower)

### Model Persistence

Your fine-tuned model stays on the host machine:
- Docker only mounts it as a read-only volume
- Rebuilding the image doesn't affect your model
- Safe to delete containers and images

### Outputs Persistence

Generated audio files persist on your host:
- `./outputs/` directory
- Survives container restarts/rebuilds

---

## 🤝 Contributing

This is your personal deployment. To customize:

1. Modify `app/main.py` for UI changes
2. Modify `app/inference.py` for generation logic
3. Modify `app/config.py` for settings

---

## 📄 License

This deployment uses:
- **Your fine-tuned model**: Your license
- **Spark-TTS**: Apache 2.0
- **Qwen2**: Apache 2.0
- **Gradio**: Apache 2.0

---

## 🎉 Success Checklist

- [x] Fine-tuned Khmer model loaded (not original pretrained)
- [x] BiCodec decoder loaded successfully
- [x] Gradio interface accessible at http://localhost:7860
- [x] Khmer text input works
- [x] Speech generation produces audio
- [x] Audio files saved to `outputs/`
- [x] Can play audio in browser
- [x] Can download WAV files

---

## 📞 Support

If you encounter issues:

1. Check the logs: `docker compose logs -f`
2. Run tests: `python tests/test_inference.py`
3. Verify model files are present
4. Ensure Docker Desktop is running
5. Check system resources (RAM, disk space)

---

**Enjoy your fine-tuned Khmer Spark-TTS system! 🎙️🇰🇭**

