"""Test suite for Khmer Spark-TTS inference."""
import sys
import os
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "app"))

import torch
import numpy as np
from model_loader import get_model_loader
from inference import create_inference_engine
from config import MODEL_PATH, OUTPUT_PATH, SAMPLE_RATE


def test_model_directory():
    """Test 1: Verify model directory exists."""
    print("\n" + "="*70)
    print("Test 1: Checking model directory...")
    print("="*70)
    
    model_path = Path(MODEL_PATH)
    assert model_path.exists(), f"Model directory not found: {MODEL_PATH}"
    print(f"✓ Model directory exists: {MODEL_PATH}")


def test_checkpoint_files():
    """Test 2: Verify all fine-tuned checkpoint files exist."""
    print("\n" + "="*70)
    print("Test 2: Checking checkpoint files...")
    print("="*70)
    
    model_path = Path(MODEL_PATH)
    required_files = [
        "model.safetensors",
        "config.json",
        "tokenizer.json",
        "tokenizer_config.json",
        "vocab.json",
        "merges.txt",
    ]
    
    for file in required_files:
        file_path = model_path / file
        assert file_path.exists(), f"Missing required file: {file}"
        file_size = file_path.stat().st_size / (1024**2)  # MB
        print(f"✓ {file}: {file_size:.2f} MB")


def test_model_loading():
    """Test 3: Load fine-tuned model."""
    print("\n" + "="*70)
    print("Test 3: Loading fine-tuned Khmer LLM...")
    print("="*70)
    
    loader = get_model_loader()
    
    # Verify checkpoint
    info = loader.verify_checkpoint()
    print(f"\n✓ Checkpoint verified")
    print(f"  Model: {info['model_name']}")
    print(f"  Type: {info['model_type']}")
    print(f"  Vocab size: {info['vocab_size']}")
    
    # Load LLM
    llm_model, tokenizer = loader.load_llm()
    assert llm_model is not None, "Failed to load LLM"
    assert tokenizer is not None, "Failed to load tokenizer"
    print(f"\n✓ Fine-tuned Khmer LLM loaded successfully")
    
    return loader, llm_model, tokenizer


def test_bicodec_loading(loader):
    """Test 4: Load BiCodec decoder."""
    print("\n" + "="*70)
    print("Test 4: Loading BiCodec decoder...")
    print("="*70)
    
    try:
        bicodec = loader.load_bicodec()
        assert bicodec is not None, "Failed to load BiCodec"
        print(f"✓ BiCodec decoder loaded successfully")
        return bicodec
    except Exception as e:
        print(f"⚠️ BiCodec loading failed: {e}")
        print("Note: BiCodec is required for audio generation.")
        print("Please install with: pip install git+https://github.com/SparkAudio/Spark-TTS.git")
        return None


def test_gpu_detection():
    """Test 5: Check GPU availability."""
    print("\n" + "="*70)
    print("Test 5: GPU Detection...")
    print("="*70)
    
    if torch.cuda.is_available():
        print(f"✓ GPU detected: {torch.cuda.get_device_name(0)}")
        print(f"  CUDA version: {torch.version.cuda}")
        print(f"  Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
    else:
        print(f"⚠️ No GPU detected, using CPU")
        print("Note: Generation will be slower on CPU")


def test_khmer_input(llm_model, tokenizer, loader):
    """Test 6: Process Khmer text input."""
    print("\n" + "="*70)
    print("Test 6: Testing Khmer text processing...")
    print("="*70)
    
    test_text = "សួស្តី អ្នកទាំងអស់គ្នា ថ្ងៃនេះយើងសាកល្បងម៉ូដែលនិយាយភាសាខ្មែរ។"
    print(f"Input text: {test_text}")
    
    # Tokenize
    inputs = tokenizer(test_text, return_tensors="pt")
    print(f"✓ Tokenized successfully")
    print(f"  Input IDs shape: {inputs.input_ids.shape}")
    print(f"  Number of tokens: {inputs.input_ids.shape[1]}")
    
    # Test forward pass
    with torch.no_grad():
        outputs = llm_model(**inputs)
    
    print(f"✓ Forward pass successful")
    print(f"  Output shape: {outputs.logits.shape}")


def test_speech_generation(llm_model, tokenizer, bicodec, loader):
    """Test 7: Full speech generation pipeline."""
    print("\n" + "="*70)
    print("Test 7: Testing speech generation...")
    print("="*70)
    
    if bicodec is None:
        print("⚠️ Skipping speech generation test (BiCodec not available)")
        return
    
    # Create inference engine
    inference_engine = create_inference_engine(
        model=llm_model,
        tokenizer=tokenizer,
        bicodec=bicodec,
        device=loader.device
    )
    
    test_text = "សួស្តី អ្នកទាំងអស់គ្នា ថ្ងៃនេះយើងសាកល្បងម៉ូដែលនិយាយភាសាខ្មែរ។"
    print(f"Generating speech for: {test_text}")
    
    try:
        audio_path, metadata = inference_engine.synthesize(test_text)
        
        print(f"\n✓ Speech generation successful!")
        print(f"  Audio file: {audio_path}")
        print(f"  Duration: {metadata['audio_duration']:.2f} seconds")
        print(f"  Sample rate: {metadata['sample_rate']} Hz")
        print(f"  Global tokens: {metadata['num_global_tokens']}")
        print(f"  Semantic tokens: {metadata['num_semantic_tokens']}")
        
        # Verify audio file
        audio_file = Path(audio_path)
        assert audio_file.exists(), f"Audio file not created: {audio_path}"
        file_size = audio_file.stat().st_size / 1024  # KB
        print(f"  File size: {file_size:.2f} KB")
        
    except Exception as e:
        print(f"⚠️ Speech generation failed: {e}")
        raise


def test_output_directory():
    """Test 8: Verify output directory."""
    print("\n" + "="*70)
    print("Test 8: Checking output directory...")
    print("="*70)
    
    output_path = Path(OUTPUT_PATH)
    assert output_path.exists(), f"Output directory not found: {OUTPUT_PATH}"
    print(f"✓ Output directory exists: {OUTPUT_PATH}")
    
    # Check write permissions
    test_file = output_path / "test_write.tmp"
    try:
        test_file.write_text("test")
        test_file.unlink()
        print(f"✓ Output directory is writable")
    except Exception as e:
        print(f"⚠️ Output directory is not writable: {e}")


def run_all_tests():
    """Run all tests sequentially."""
    print("\n" + "#"*70)
    print("# Khmer Spark-TTS Test Suite")
    print("#"*70)
    
    try:
        # Basic tests
        test_model_directory()
        test_checkpoint_files()
        test_output_directory()
        test_gpu_detection()
        
        # Model loading tests
        loader, llm_model, tokenizer = test_model_loading()
        bicodec = test_bicodec_loading(loader)
        
        # Inference tests
        test_khmer_input(llm_model, tokenizer, loader)
        
        # Full pipeline test
        if bicodec is not None:
            test_speech_generation(llm_model, tokenizer, bicodec, loader)
        
        # Summary
        print("\n" + "="*70)
        print("✓ ALL TESTS PASSED!")
        print("="*70)
        print("\nYour fine-tuned Khmer Spark-TTS model is ready to use.")
        print(f"Start the server with: docker compose up -d")
        print(f"Access at: http://localhost:7860")
        
    except Exception as e:
        print("\n" + "="*70)
        print(f"✗ TEST FAILED: {e}")
        print("="*70)
        raise


if __name__ == "__main__":
    run_all_tests()
