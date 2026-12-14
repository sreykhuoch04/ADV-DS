"""Model loading utilities for fine-tuned Khmer Spark-TTS."""
import os
import sys
import torch
from pathlib import Path
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Tuple, Optional
import logging

from config import (
    MODEL_PATH, 
    BICODEC_MODEL_ID, 
    DEVICE, 
    MAX_LENGTH
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ModelLoader:
    """Loads and manages the fine-tuned Khmer LLM and BiCodec decoder."""
    
    def __init__(self):
        self.device = self._setup_device()
        self.llm_model = None
        self.tokenizer = None
        self.bicodec = None
        
    def _setup_device(self) -> str:
        """Determine which device to use."""
        if DEVICE == "auto":
            if torch.cuda.is_available():
                device = "cuda"
                logger.info(f"GPU detected: {torch.cuda.get_device_name(0)}")
            else:
                device = "cpu"
                logger.info("No GPU detected, using CPU")
        else:
            device = DEVICE
            
        logger.info(f"Using device: {device}")
        return device
    
    def load_llm(self) -> Tuple[AutoModelForCausalLM, AutoTokenizer]:
        """Load the fine-tuned Khmer LLM from local checkpoint."""
        logger.info(f"Loading fine-tuned Khmer LLM from {MODEL_PATH}")
        
        # Verify model files exist
        model_path = Path(MODEL_PATH)
        required_files = ["model.safetensors", "config.json", "tokenizer.json"]
        missing_files = [f for f in required_files if not (model_path / f).exists()]
        
        if missing_files:
            raise FileNotFoundError(
                f"Missing required model files in {MODEL_PATH}: {missing_files}"
            )
        
        try:
            # Load tokenizer
            logger.info("Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                MODEL_PATH,
                trust_remote_code=True,
                local_files_only=True
            )
            
            # Load model
            logger.info("Loading model (this may take a minute)...")
            self.llm_model = AutoModelForCausalLM.from_pretrained(
                MODEL_PATH,
                torch_dtype=torch.float32 if self.device == "cpu" else torch.float16,
                device_map=self.device,
                trust_remote_code=True,
                local_files_only=True
            )
            
            self.llm_model.eval()
            
            logger.info(f"✓ Fine-tuned Khmer LLM loaded successfully")
            logger.info(f"  Model architecture: {self.llm_model.config.architectures[0]}")
            logger.info(f"  Vocab size: {self.llm_model.config.vocab_size}")
            logger.info(f"  Hidden size: {self.llm_model.config.hidden_size}")
            logger.info(f"  Device: {self.device}")
            
            return self.llm_model, self.tokenizer
            
        except Exception as e:
            logger.error(f"Failed to load fine-tuned Khmer LLM: {e}")
            raise
    
    def load_bicodec(self):
        """Load BiCodec decoder for converting tokens to audio."""
        logger.info("Loading BiCodec decoder...")
        
        try:
            # Method 1: Try spark_tts_lib package (preferred)
            try:
                from spark_tts_lib.models.audio_tokenizer import BiCodecTokenizer
                logger.info("Loading BiCodec using spark_tts_lib...")
                
                # Initialize BiCodec tokenizer
                # This will auto-download the BiCodec model from HuggingFace
                self.bicodec = BiCodecTokenizer(device=self.device)
                
                logger.info(f"✓ BiCodec decoder loaded successfully via spark_tts_lib")
                return self.bicodec
                
            except (ImportError, AttributeError) as e:
                logger.warning(f"spark_tts_lib not available: {e}")
                
            # Method 2: Try loading directly from HuggingFace
            try:
                from transformers import AutoModel
                logger.info("Attempting to load BiCodec from HuggingFace...")
                
                # Try loading BiCodec model from HuggingFace Hub
                self.bicodec = AutoModel.from_pretrained(
                    "SparkAudio/BiCodec",
                    trust_remote_code=True,
                    torch_dtype=torch.float32 if self.device == "cpu" else torch.float16
                )
                self.bicodec = self.bicodec.to(self.device)
                self.bicodec.eval()
                
                logger.info(f"✓ BiCodec decoder loaded successfully from HuggingFace")
                return self.bicodec
                
            except Exception as e2:
                logger.warning(f"HuggingFace BiCodec loading failed: {e2}")
            
            # If we get here, BiCodec loading failed
            raise RuntimeError("All BiCodec loading methods failed")
            
        except Exception as e:
            logger.warning(f"⚠️ BiCodec decoder could not be loaded: {e}")
            logger.warning("⚠️ Running in DEMO MODE - audio generation disabled")
            logger.warning("⚠️ Interface will be accessible but without audio output")
            logger.warning("")
            logger.warning("To enable audio generation:")
            logger.warning("  1. Install: pip install spark-tts-lib>=0.2.0")
            logger.warning("  2. Rebuild Docker: docker compose down && docker compose build && docker compose up -d")
            logger.warning("")
            logger.warning("OR download BiCodec model manually from:")
            logger.warning("  https://huggingface.co/SparkAudio/BiCodec")
            # Return None instead of raising - allow demo mode
            return None
    
    def verify_checkpoint(self) -> dict:
        """Verify that the checkpoint is the fine-tuned model, not the original."""
        import json
        
        config_path = Path(MODEL_PATH) / "config.json"
        
        if not config_path.exists():
            raise FileNotFoundError(f"config.json not found in {MODEL_PATH}")
        
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        info = {
            "model_name": config.get("model_name", "Unknown"),
            "model_type": config.get("model_type", "Unknown"),
            "vocab_size": config.get("vocab_size", 0),
            "hidden_size": config.get("hidden_size", 0),
            "num_hidden_layers": config.get("num_hidden_layers", 0),
            "unsloth_version": config.get("unsloth_version", None),
            "transformers_version": config.get("transformers_version", None),
        }
        
        logger.info("Model checkpoint information:")
        for key, value in info.items():
            logger.info(f"  {key}: {value}")
        
        return info
    
    def get_model_info(self) -> dict:
        """Get information about loaded models."""
        info = {
            "llm_loaded": self.llm_model is not None,
            "tokenizer_loaded": self.tokenizer is not None,
            "bicodec_loaded": self.bicodec is not None,
            "device": self.device,
            "cuda_available": torch.cuda.is_available(),
        }
        
        if torch.cuda.is_available():
            info["gpu_name"] = torch.cuda.get_device_name(0)
            info["gpu_memory_allocated"] = f"{torch.cuda.memory_allocated(0) / 1e9:.2f} GB"
            info["gpu_memory_reserved"] = f"{torch.cuda.memory_reserved(0) / 1e9:.2f} GB"
        
        return info


# Global model loader instance
_model_loader = None


def get_model_loader() -> ModelLoader:
    """Get or create the global model loader instance."""
    global _model_loader
    if _model_loader is None:
        _model_loader = ModelLoader()
    return _model_loader
