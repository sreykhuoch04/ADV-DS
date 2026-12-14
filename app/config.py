"""Configuration settings for Khmer Spark-TTS deployment."""
import os
from pathlib import Path

# Model paths
MODEL_PATH = os.getenv("MODEL_PATH", "/app/model")
BICODEC_MODEL_ID = os.getenv("BICODEC_MODEL_ID", "vokra/bicodec")
OUTPUT_PATH = os.getenv("OUTPUT_PATH", "/app/outputs")

# Server configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "7860"))

# Device configuration
DEVICE = os.getenv("DEVICE", "auto")  # auto, cuda, cpu

# Model settings
MAX_LENGTH = int(os.getenv("MAX_LENGTH", "2048"))
SAMPLE_RATE = 16000  # BiCodec sample rate

# Generation parameters
DEFAULT_TEMPERATURE = float(os.getenv("TEMPERATURE", "1.0"))
DEFAULT_TOP_P = float(os.getenv("TOP_P", "0.9"))
DEFAULT_TOP_K = int(os.getenv("TOP_K", "50"))

# BiCodec token configuration
NUM_GLOBAL_TOKENS = 32
GLOBAL_TOKEN_START = 151665  # <|bicodec_global_0|>
SEMANTIC_TOKEN_START = 151793  # <|bicodec_semantic_0|>

# Ensure output directory exists
Path(OUTPUT_PATH).mkdir(parents=True, exist_ok=True)

# Example Khmer sentences
EXAMPLE_SENTENCES = [
    "សួស្តី អ្នកទាំងអស់គ្នា ថ្ងៃនេះយើងសាកល្បងម៉ូដែលនិយាយភាសាខ្មែរ។",
    "ប្រទេសកម្ពុជាមានប្រវត្តិសាស្រ្តយូរលង់ និងវប្បធម៌ដ៏សម្បូរបែប។",
    "បច្ចេកវិទ្យាថ្មីៗកំពុងផ្លាស់ប្តូរពិភពលោករបស់យើង។",
]
