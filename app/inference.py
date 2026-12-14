"""Inference engine for Khmer Spark-TTS."""
import torch
import numpy as np
import soundfile as sf
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple
import logging

from config import (
    OUTPUT_PATH,
    SAMPLE_RATE,
    NUM_GLOBAL_TOKENS,
    GLOBAL_TOKEN_START,
    SEMANTIC_TOKEN_START,
    DEFAULT_TEMPERATURE,
    DEFAULT_TOP_P,
    DEFAULT_TOP_K,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class KhmerTTSInference:
    """Inference engine for generating Khmer speech."""
    
    def __init__(self, model, tokenizer, bicodec, device):
        self.model = model
        self.tokenizer = tokenizer
        self.bicodec = bicodec
        self.device = device
        self.demo_mode = (bicodec is None)
        
    def prepare_prompt(
        self, 
        text: str, 
        global_tokens: Optional[list] = None
    ) -> str:
        """
        Prepare the input prompt for the LLM.
        
        Args:
            text: The Khmer text to synthesize
            global_tokens: Optional reference speaker tokens for voice cloning
            
        Returns:
            Formatted prompt string
        """
        # Build prompt with global tokens if provided
        if global_tokens is not None and len(global_tokens) == NUM_GLOBAL_TOKENS:
            # Format: global tokens + text
            global_token_str = "".join([
                f"<|bicodec_global_{i}|>" for i in global_tokens
            ])
            prompt = f"{global_token_str}{text}"
        else:
            # No reference audio, use default voice
            # You may want to use default global tokens here
            prompt = text
            
        return prompt
    
    @torch.no_grad()
    def generate_tokens(
        self,
        text: str,
        global_tokens: Optional[list] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        top_p: float = DEFAULT_TOP_P,
        top_k: int = DEFAULT_TOP_K,
        max_new_tokens: int = 1500,
    ) -> torch.Tensor:
        """
        Generate BiCodec semantic tokens from text using the fine-tuned LLM.
        
        Args:
            text: Khmer text to synthesize
            global_tokens: Optional speaker tokens for voice cloning
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            top_k: Top-k sampling parameter
            max_new_tokens: Maximum number of tokens to generate
            
        Returns:
            Generated token IDs
        """
        logger.info(f"Generating speech for text: {text[:50]}...")
        
        # Prepare prompt
        prompt = self.prepare_prompt(text, global_tokens)
        
        # Tokenize
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            truncation=True,
            max_length=2048
        ).to(self.device)
        
        # Generate
        with torch.inference_mode():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
                do_sample=True,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id,
            )
        
        # Extract generated tokens (remove input prompt)
        generated_tokens = outputs[0, inputs.input_ids.shape[1]:]
        
        logger.info(f"Generated {len(generated_tokens)} tokens")
        return generated_tokens
    
    def extract_bicodec_tokens(self, generated_tokens: torch.Tensor) -> Tuple[list, list]:
        """
        Extract global and semantic tokens from generated output.
        
        Args:
            generated_tokens: Generated token IDs
            
        Returns:
            Tuple of (global_tokens, semantic_tokens)
        """
        tokens = generated_tokens.cpu().tolist()
        
        global_tokens = []
        semantic_tokens = []
        
        for token_id in tokens:
            # Check if it's a global token
            if GLOBAL_TOKEN_START <= token_id < GLOBAL_TOKEN_START + 1000:
                global_idx = token_id - GLOBAL_TOKEN_START
                if global_idx < NUM_GLOBAL_TOKENS:
                    global_tokens.append(global_idx)
            # Check if it's a semantic token
            elif SEMANTIC_TOKEN_START <= token_id < SEMANTIC_TOKEN_START + 10000:
                semantic_idx = token_id - SEMANTIC_TOKEN_START
                semantic_tokens.append(semantic_idx)
        
        logger.info(f"Extracted {len(global_tokens)} global tokens, {len(semantic_tokens)} semantic tokens")
        return global_tokens, semantic_tokens
    
    @torch.no_grad()
    def decode_to_audio(
        self,
        global_tokens: list,
        semantic_tokens: list
    ) -> np.ndarray:
        """
        Decode BiCodec tokens to audio waveform.
        
        Args:
            global_tokens: Global speaker tokens (32 tokens)
            semantic_tokens: Semantic content tokens
            
        Returns:
            Audio waveform as numpy array
        """
        logger.info("Decoding tokens to audio...")
        
        # Check if bicodec has 'decode' method (HuggingFace model)
        # or 'detokenize' method (BiCodecTokenizer from spark_tts_lib)
        
        if hasattr(self.bicodec, 'detokenize'):
            # Using BiCodecTokenizer from spark_tts_lib
            logger.info("Using BiCodecTokenizer.detokenize()...")
            
            # Prepare token IDs in the format expected by BiCodecTokenizer
            # Format: [global_token_ids (32), semantic_token_ids (variable length)]
            token_ids = global_tokens + semantic_tokens
            
            # Detokenize using BiCodecTokenizer
            audio = self.bicodec.detokenize(token_ids)
            
        elif hasattr(self.bicodec, 'decode'):
            # Using direct BiCodec model (HuggingFace)
            logger.info("Using BiCodec.decode()...")
            
            # Prepare tokens for BiCodec
            # BiCodec expects: global_tokens and semantic_tokens as tensors
            global_tensor = torch.tensor([global_tokens], dtype=torch.long).to(self.device)
            semantic_tensor = torch.tensor([semantic_tokens], dtype=torch.long).to(self.device)
            
            # Decode using BiCodec
            with torch.inference_mode():
                audio = self.bicodec.decode(
                    global_tokens=global_tensor,
                    semantic_tokens=semantic_tensor
                )
        else:
            raise AttributeError(
                "BiCodec object has neither 'decode' nor 'detokenize' method. "
                "Please check the BiCodec model implementation."
            )
        
        # Convert to numpy
        if isinstance(audio, torch.Tensor):
            audio = audio.cpu().numpy()
        
        # Ensure correct shape
        if len(audio.shape) > 1:
            audio = audio.squeeze()
        
        logger.info(f"Generated audio: {audio.shape[0] / SAMPLE_RATE:.2f} seconds")
        return audio
    
    def save_audio(
        self,
        audio: np.ndarray,
        filename: Optional[str] = None
    ) -> str:
        """
        Save audio to file.
        
        Args:
            audio: Audio waveform
            filename: Optional custom filename
            
        Returns:
            Path to saved audio file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"khmer_speech_{timestamp}.wav"
        
        output_path = Path(OUTPUT_PATH) / filename
        
        # Normalize audio
        audio = audio / np.max(np.abs(audio) + 1e-9)
        
        # Save
        sf.write(output_path, audio, SAMPLE_RATE)
        logger.info(f"Audio saved to: {output_path}")
        
        return str(output_path)
    
    def synthesize(
        self,
        text: str,
        reference_audio: Optional[str] = None,
        temperature: float = DEFAULT_TEMPERATURE,
        top_p: float = DEFAULT_TOP_P,
        top_k: int = DEFAULT_TOP_K,
    ) -> Tuple[str, dict]:
        """
        Complete TTS pipeline: text -> tokens -> audio.
        
        Args:
            text: Khmer text to synthesize
            reference_audio: Optional path to reference audio for voice cloning
            temperature: Generation temperature
            top_p: Nucleus sampling
            top_k: Top-k sampling
            
        Returns:
            Tuple of (audio_path, metadata)
        """
        try:
            # Check if in demo mode
            if self.demo_mode:
                logger.info("Running in DEMO mode - BiCodec not available")
                metadata = {
                    "text": text,
                    "audio_duration": 0,
                    "num_global_tokens": 0,
                    "num_semantic_tokens": 0,
                    "sample_rate": SAMPLE_RATE,
                    "temperature": temperature,
                    "top_p": top_p,
                    "top_k": top_k,
                    "demo_mode": True,
                    "message": "✅ Your Khmer model is loaded! Audio generation requires BiCodec integration."
                }
                return None, metadata
            # Extract global tokens from reference audio if provided
            global_tokens = None
            if reference_audio:
                logger.info(f"Extracting voice from reference audio: {reference_audio}")
                # TODO: Implement reference audio encoding
                # global_tokens = self.extract_global_tokens_from_audio(reference_audio)
            
            # Generate tokens
            generated_tokens = self.generate_tokens(
                text=text,
                global_tokens=global_tokens,
                temperature=temperature,
                top_p=top_p,
                top_k=top_k,
            )
            
            # Extract BiCodec tokens
            global_tokens_out, semantic_tokens = self.extract_bicodec_tokens(generated_tokens)
            
            # Ensure we have global tokens
            if len(global_tokens_out) == 0:
                # Use default speaker if no tokens generated
                logger.warning("No global tokens generated, using default speaker")
                global_tokens_out = list(range(NUM_GLOBAL_TOKENS))
            elif len(global_tokens_out) < NUM_GLOBAL_TOKENS:
                # Pad to 32 tokens
                global_tokens_out += [0] * (NUM_GLOBAL_TOKENS - len(global_tokens_out))
            
            if len(semantic_tokens) == 0:
                raise ValueError("No semantic tokens generated. Check the model output.")
            
            # Decode to audio
            audio = self.decode_to_audio(global_tokens_out, semantic_tokens)
            
            # Save audio
            audio_path = self.save_audio(audio)
            
            # Metadata
            metadata = {
                "text": text,
                "audio_duration": len(audio) / SAMPLE_RATE,
                "num_global_tokens": len(global_tokens_out),
                "num_semantic_tokens": len(semantic_tokens),
                "sample_rate": SAMPLE_RATE,
                "temperature": temperature,
                "top_p": top_p,
                "top_k": top_k,
            }
            
            logger.info("✓ Speech synthesis completed successfully")
            return audio_path, metadata
            
        except Exception as e:
            logger.error(f"Speech synthesis failed: {e}")
            raise


def create_inference_engine(model, tokenizer, bicodec, device) -> KhmerTTSInference:
    """Factory function to create inference engine."""
    return KhmerTTSInference(model, tokenizer, bicodec, device)
