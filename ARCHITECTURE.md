# Khmer Spark-TTS Architecture

This document explains the technical architecture of your fine-tuned Khmer Spark-TTS deployment.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Container                         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                 Gradio Web Interface                    │ │
│  │              (app/main.py - Port 7860)                  │ │
│  └───────────────────────┬────────────────────────────────┘ │
│                          │                                   │
│  ┌───────────────────────▼────────────────────────────────┐ │
│  │              Inference Engine                           │ │
│  │             (app/inference.py)                          │ │
│  │                                                          │ │
│  │  • Prompt preparation                                   │ │
│  │  • Token generation                                     │ │
│  │  • Audio decoding                                       │ │
│  │  • File management                                      │ │
│  └───────────┬─────────────────────┬──────────────────────┘ │
│              │                     │                         │
│  ┌───────────▼──────────┐  ┌──────▼─────────────────────┐  │
│  │  Fine-Tuned Khmer    │  │   BiCodec Decoder          │  │
│  │  LLM (Qwen2-0.5B)    │  │   (Audio Model)            │  │
│  │                      │  │                             │  │
│  │  • 500M parameters   │  │  • Token → Audio            │  │
│  │  • Khmer optimized   │  │  • 16kHz output             │  │
│  │  • BiCodec tokens    │  │  • 32 global tokens         │  │
│  └──────────────────────┘  └────────────────────────────┘  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
         ▲                              │
         │ Volume Mount                 │ Volume Mount
         │ (read-only)                  │ (read-write)
    ┌────┴────┐                    ┌────▼─────┐
    │  model/ │                    │ outputs/ │
    │         │                    │          │
    │ 1.88 GB │                    │ WAV files│
    └─────────┘                    └──────────┘
```

---

## 🧩 Component Breakdown

### 1. Gradio Web Interface (`app/main.py`)

**Purpose:** User-facing web application

**Responsibilities:**
- Accepts Khmer text input
- Provides generation controls (temperature, top-p, top-k)
- Displays generation status
- Plays generated audio
- Provides download functionality
- Shows metadata and information

**Technology:**
- Gradio 5.0+
- Real-time audio playback
- Khmer font support
- Responsive design

**Entry Point:**
```python
def main():
    initialize_models()      # Load all models
    interface = create_gradio_interface()
    interface.launch(server_name="0.0.0.0", server_port=7860)
```

---

### 2. Inference Engine (`app/inference.py`)

**Purpose:** Core TTS pipeline orchestration

**Key Classes:**

#### `KhmerTTSInference`
Main inference engine that coordinates the entire TTS pipeline.

**Methods:**

```python
prepare_prompt(text, global_tokens=None)
├─→ Formats input with BiCodec tokens
└─→ Returns: formatted prompt string

generate_tokens(text, global_tokens=None, temperature=1.0, ...)
├─→ Tokenizes input
├─→ Calls LLM.generate()
└─→ Returns: generated token IDs

extract_bicodec_tokens(generated_tokens)
├─→ Parses global tokens (speaker)
├─→ Parses semantic tokens (content)
└─→ Returns: (global_tokens, semantic_tokens)

decode_to_audio(global_tokens, semantic_tokens)
├─→ Converts tokens to audio via BiCodec
└─→ Returns: numpy audio array

synthesize(text, reference_audio=None, ...)
├─→ Full pipeline orchestration
├─→ generate_tokens() → extract_bicodec_tokens() → decode_to_audio()
└─→ Returns: (audio_path, metadata)
```

**Pipeline Flow:**

```
User Text (Khmer)
      ↓
prepare_prompt() → "text + optional global tokens"
      ↓
generate_tokens() → LLM forward pass
      ↓
Token IDs [151665, 151666, ..., 151793, 151794, ...]
      ↓
extract_bicodec_tokens()
      ↓
global_tokens: [0, 1, 2, ..., 31]  (32 tokens - speaker)
semantic_tokens: [42, 15, 89, ...]  (variable - content)
      ↓
decode_to_audio()
      ↓
Audio waveform (numpy array)
      ↓
save_audio() → WAV file
```

---

### 3. Model Loader (`app/model_loader.py`)

**Purpose:** Handles model initialization and management

**Key Classes:**

#### `ModelLoader`
Singleton pattern for loading and caching models.

**Methods:**

```python
_setup_device()
├─→ Detects GPU/CPU
└─→ Returns: device string

load_llm()
├─→ Verifies checkpoint files
├─→ Loads tokenizer
├─→ Loads fine-tuned LLM
└─→ Returns: (model, tokenizer)

load_bicodec()
├─→ Downloads/loads BiCodec decoder
└─→ Returns: bicodec model

verify_checkpoint()
├─→ Reads config.json
├─→ Validates model architecture
└─→ Returns: checkpoint info dict

get_model_info()
├─→ Collects system information
└─→ Returns: status dict
```

**Loading Sequence:**

```
1. Verify model directory
   └─→ Check model.safetensors exists
   
2. Read config.json
   └─→ Verify model_type, vocab_size, architecture
   
3. Load tokenizer
   └─→ AutoTokenizer.from_pretrained(MODEL_PATH)
   
4. Load fine-tuned LLM
   └─→ AutoModelForCausalLM.from_pretrained(MODEL_PATH)
   └─→ Set dtype (float16 for GPU, float32 for CPU)
   └─→ Move to device
   └─→ Set to eval mode
   
5. Load BiCodec
   └─→ AutoModel.from_pretrained(BICODEC_MODEL_ID)
   └─→ Move to device
   └─→ Set to eval mode

6. Return initialized models
```

---

### 4. Configuration (`app/config.py`)

**Purpose:** Centralized configuration management

**Key Settings:**

```python
# Paths
MODEL_PATH = "/app/model"           # Fine-tuned checkpoint
BICODEC_MODEL_ID = "SparkAudio/BiCodec"
OUTPUT_PATH = "/app/outputs"

# Server
HOST = "0.0.0.0"
PORT = 7860

# Device
DEVICE = "auto"  # auto-detect GPU/CPU

# Generation defaults
DEFAULT_TEMPERATURE = 1.0
DEFAULT_TOP_P = 0.9
DEFAULT_TOP_K = 50

# BiCodec token ranges
GLOBAL_TOKEN_START = 151665    # <|bicodec_global_0|>
SEMANTIC_TOKEN_START = 151793  # <|bicodec_semantic_0|>
NUM_GLOBAL_TOKENS = 32

# Audio
SAMPLE_RATE = 16000  # 16 kHz
```

---

## 🔄 Data Flow

### Complete Request Flow

```
1. USER ACTION: Enter Khmer text in Gradio interface
   ↓
2. GRADIO: Capture input + parameters
   ↓
3. INFERENCE ENGINE: synthesize(text, ...)
   ↓
4. PREPARE PROMPT: Format text with BiCodec tokens
   Input: "សួស្តី អ្នកទាំងអស់គ្នា"
   Output: "សួស្តី អ្នកទាំងអស់គ្នា" (or with global tokens if reference audio)
   ↓
5. TOKENIZE: Convert to token IDs
   Tokenizer: Qwen2 tokenizer (vocab_size=166000)
   Output: [101, 523, 8234, ..., 102]
   ↓
6. LLM GENERATE: Fine-tuned Qwen2 forward pass
   Model: Your fine-tuned Khmer Spark-TTS LLM
   Temperature: 1.0, Top-P: 0.9, Top-K: 50
   Max tokens: 1500
   ↓
7. GENERATED TOKENS: BiCodec token sequence
   Output: [151665, 151666, ..., 151793, 151794, 151795, ...]
   ↓
8. EXTRACT TOKENS: Parse global + semantic
   Global: [0, 1, 2, ..., 31] (32 tokens)
   Semantic: [42, 15, 89, 103, ...] (variable length)
   ↓
9. BICODEC DECODE: Tokens → Audio waveform
   Input: global_tokens (32), semantic_tokens (variable)
   Process: Neural audio synthesis
   Output: numpy array [samples], 16kHz
   ↓
10. SAVE AUDIO: Write WAV file
    Format: 16-bit PCM, mono, 16kHz
    Location: /app/outputs/khmer_speech_TIMESTAMP.wav
    ↓
11. RETURN TO GRADIO: Audio path + metadata
    ↓
12. USER: Listen/download audio
```

---

## 🧠 Model Architecture Details

### Fine-Tuned Khmer LLM (Qwen2ForCausalLM)

**Base Architecture:**
```
Qwen2ForCausalLM
├─ Embedding Layer (vocab_size=166000, hidden_size=896)
├─ 24 Transformer Layers
│  ├─ Multi-Head Attention (14 heads)
│  ├─ Feed-Forward Network (intermediate_size=4864)
│  ├─ RMS LayerNorm
│  └─ Residual Connections
└─ Language Modeling Head (896 → 166000)
```

**Specifications:**
- Parameters: ~500M (0.5B)
- Hidden Size: 896
- Layers: 24
- Attention Heads: 14
- Key-Value Heads: 2 (Grouped Query Attention)
- Vocab Size: 166,000
- Context Length: 32,768 tokens
- Activation: SiLU (Swish)
- Normalization: RMS LayerNorm
- Position Encoding: RoPE (Rotary Position Embedding)

**Fine-Tuned For:**
- Khmer language modeling
- BiCodec token prediction
- Text-to-speech synthesis
- Speaker control via global tokens

**Token Types:**

1. **Regular Tokens** (0-151664): Text tokens
2. **BiCodec Global Tokens** (151665-151792): 128 tokens for speaker identity
   - Used: First 32 tokens (151665-151696)
   - Format: `<|bicodec_global_0|>` to `<|bicodec_global_31|>`
3. **BiCodec Semantic Tokens** (151793+): Content tokens
   - Variable codebook size
   - Format: `<|bicodec_semantic_0|>`, `<|bicodec_semantic_1|>`, ...

---

### BiCodec Decoder

**Purpose:** Convert discrete tokens to continuous audio waveform

**Architecture:**
```
BiCodec
├─ Global Token Encoder (32 tokens → speaker embedding)
├─ Semantic Token Encoder (variable → content embedding)
├─ Token Fusion Layer
├─ Upsampling Layers (50Hz → 16kHz)
└─ Waveform Generator
```

**Input:**
- Global tokens: `[batch, 32]` (int64) - Speaker identity
- Semantic tokens: `[batch, seq_len]` (int64) - Content

**Output:**
- Audio: `[batch, samples]` (float32) - Waveform at 16kHz

**Specifications:**
- Sample rate: 16 kHz
- Token rate: 50 Hz (semantic)
- Global tokens: 32 (fixed)
- Semantic tokens: ~50 tokens per second of audio
- Latency: Minimal (non-autoregressive decoding)

---

## 🐳 Docker Architecture

### Container Structure

```
Docker Container (Python 3.11-slim)
│
├─ /app/                      # Application root
│  ├─ app/                    # Python package
│  │  ├─ main.py
│  │  ├─ inference.py
│  │  ├─ model_loader.py
│  │  └─ config.py
│  │
│  ├─ model/                  # Mounted from host (read-only)
│  │  └─ model.safetensors    # Your fine-tuned checkpoint
│  │
│  └─ outputs/                # Mounted from host (read-write)
│     └─ *.wav                # Generated audio files
│
├─ System Libraries
│  ├─ libsndfile1             # Audio I/O
│  ├─ ffmpeg                  # Audio processing
│  └─ build-essential         # Compilation tools
│
└─ Python Environment
   ├─ PyTorch 2.0+            # Deep learning framework
   ├─ Transformers 4.57+      # HuggingFace models
   ├─ Gradio 5.0+             # Web interface
   ├─ soundfile               # Audio I/O
   └─ Other dependencies
```

### Volume Mounts

**Why use volumes?**

1. **Model Protection:** 1.88 GB checkpoint stays on host
2. **Fast Rebuilds:** No need to copy model into image
3. **Persistent Outputs:** Generated files survive container restarts
4. **Easy Updates:** Modify code without affecting model

**Mount Configuration:**

```yaml
volumes:
  # Fine-tuned model (read-only)
  - ./model:/app/model:ro
  
  # Generated outputs (read-write)
  - ./outputs:/app/outputs
```

---

## 🔧 Optimization Strategies

### Memory Management

**GPU Mode:**
```python
# Use half precision for inference
torch_dtype = torch.float16

# Enable inference mode
with torch.inference_mode():
    outputs = model.generate(...)

# Clear cache after generation
torch.cuda.empty_cache()
```

**CPU Mode:**
```python
# Use full precision for stability
torch_dtype = torch.float32

# No gradient computation
with torch.no_grad():
    outputs = model.generate(...)
```

### Generation Optimization

**Speed vs Quality Trade-offs:**

**Fast Generation:**
```python
temperature = 0.7     # More deterministic
top_p = 0.85          # Focus on likely tokens
top_k = 20            # Limit choices
max_new_tokens = 800  # Shorter outputs
```

**High Quality:**
```python
temperature = 1.0     # More diverse
top_p = 0.95          # Consider more options
top_k = 50            # Wider selection
max_new_tokens = 1500 # Longer outputs
```

---

## 📊 Performance Characteristics

### Model Loading Time

| Hardware | First Load | Subsequent |
|----------|-----------|------------|
| CPU (i7) | 60s | 30s |
| GPU (GTX 1060) | 30s | 15s |
| GPU (RTX 3060) | 20s | 10s |

### Generation Time (per sentence ~20 words)

| Hardware | Time | Throughput |
|----------|------|------------|
| CPU | 30-60s | 0.3-0.6 words/s |
| GPU (GTX 1060) | 10-20s | 1-2 words/s |
| GPU (RTX 3060) | 5-10s | 2-4 words/s |

### Memory Usage

| Component | CPU Mode | GPU Mode |
|-----------|----------|----------|
| Model (LLM) | 2.5 GB RAM | 1.5 GB VRAM |
| BiCodec | 1.0 GB RAM | 0.5 GB VRAM |
| Gradio | 0.5 GB RAM | 0.5 GB RAM |
| **Total** | **~4 GB RAM** | **~2 GB VRAM + 1 GB RAM** |

---

## 🔐 Security Architecture

### Container Isolation

**What's isolated:**
- File system (except mounted volumes)
- Network (only port 7860 exposed)
- Processes
- User namespace

**What's shared:**
- Model files (read-only mount)
- Output directory (read-write mount)

### Network Security

**Current Setup (Local Only):**
```
Container: 0.0.0.0:7860 (binds to all interfaces inside container)
           ↓
Host:      localhost:7860 (only accessible from host)
```

**NOT suitable for production without:**
- Authentication layer
- HTTPS/TLS encryption
- Rate limiting
- Input validation
- Access control

---

## 🧪 Testing Architecture

### Test Suite (`tests/test_inference.py`)

**Test Coverage:**

1. **Environment Tests**
   - Model directory exists
   - Checkpoint files present
   - Output directory writable

2. **Model Loading Tests**
   - Checkpoint verification
   - LLM loads successfully
   - BiCodec loads successfully
   - Tokenizer loads

3. **Device Tests**
   - GPU detection
   - Device configuration

4. **Inference Tests**
   - Khmer text tokenization
   - Token generation
   - BiCodec token extraction
   - Audio decoding

5. **Integration Tests**
   - Full pipeline execution
   - Audio file creation
   - File format validation

---

## 🎯 Future Architecture Improvements

### Potential Enhancements

1. **Caching Layer**
   - Cache frequently used prompts
   - Precompute common global tokens
   - Memoize BiCodec outputs

2. **Batch Processing**
   - Process multiple texts simultaneously
   - Optimize GPU utilization
   - Queue management

3. **Model Optimization**
   - Quantization (INT8/FP16)
   - Model pruning
   - Knowledge distillation

4. **API Layer**
   - RESTful API endpoints
   - WebSocket for streaming
   - OpenAPI documentation

5. **Monitoring**
   - Prometheus metrics
   - Grafana dashboards
   - Performance logging

---

This architecture provides a solid foundation for local Khmer TTS deployment with Docker, balancing simplicity, performance, and maintainability.

