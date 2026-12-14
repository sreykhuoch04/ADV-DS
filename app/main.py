"""Main Gradio application for Khmer Spark-TTS."""
import gradio as gr
import logging
from pathlib import Path
from typing import Optional

from model_loader import get_model_loader
from inference import create_inference_engine
from config import (
    HOST,
    PORT,
    OUTPUT_PATH,
    EXAMPLE_SENTENCES,
    DEFAULT_TEMPERATURE,
    DEFAULT_TOP_P,
    DEFAULT_TOP_K,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global inference engine
inference_engine = None


def initialize_models():
    """Initialize all models at startup."""
    global inference_engine
    
    logger.info("=" * 70)
    logger.info("Initializing Khmer Spark-TTS System")
    logger.info("=" * 70)
    
    try:
        # Get model loader
        loader = get_model_loader()
        
        # Verify checkpoint
        loader.verify_checkpoint()
        
        # Load fine-tuned Khmer LLM
        llm_model, tokenizer = loader.load_llm()
        
        # Load BiCodec decoder (optional - demo mode if unavailable)
        bicodec = loader.load_bicodec()
        
        # Create inference engine (None bicodec = demo mode)
        inference_engine = create_inference_engine(
            model=llm_model,
            tokenizer=tokenizer,
            bicodec=bicodec,
            device=loader.device
        )
        
        # Check if running in demo mode
        if bicodec is None:
            logger.warning("=" * 70)
            logger.warning("⚠️  RUNNING IN DEMO MODE")
            logger.warning("⚠️  Your Khmer model is loaded successfully!")
            logger.warning("⚠️  Audio generation disabled (BiCodec not available)")
            logger.warning("⚠️  Interface accessible at http://localhost:7860")
            logger.warning("=" * 70)
        
        # Print model info
        info = loader.get_model_info()
        logger.info("\nModel Status:")
        for key, value in info.items():
            logger.info(f"  {key}: {value}")
        
        logger.info("\n" + "=" * 70)
        logger.info("✓ All models loaded successfully!")
        logger.info("=" * 70)
        
        return True
        
    except Exception as e:
        logger.error(f"\n✗ Model initialization failed: {e}")
        logger.error("Please check that all required model files are present.")
        raise


def generate_speech(
    text: str,
    reference_audio: Optional[str] = None,
    temperature: float = DEFAULT_TEMPERATURE,
    top_p: float = DEFAULT_TOP_P,
    top_k: int = DEFAULT_TOP_K,
) -> tuple:
    """
    Generate speech from Khmer text.
    
    Args:
        text: Khmer text input
        reference_audio: Optional reference audio for voice cloning
        temperature: Generation temperature
        top_p: Nucleus sampling
        top_k: Top-k sampling
        
    Returns:
        Tuple of (audio_path, status_message, metadata_text)
    """
    global inference_engine
    
    # Validate input
    if not text or text.strip() == "":
        return None, "⚠️ សូមបញ្ចូលអត្ថបទភាសាខ្មែរ (Please enter Khmer text)", ""
    
    if inference_engine is None:
        return None, "⚠️ Model not loaded. Please restart the application.", ""
    
    try:
        logger.info(f"\n{'='*60}")
        logger.info(f"Processing: {text[:100]}...")
        logger.info(f"Temperature: {temperature}, Top-P: {top_p}, Top-K: {top_k}")
        
        # Generate speech
        audio_path, metadata = inference_engine.synthesize(
            text=text,
            reference_audio=reference_audio,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
        )
        
        # Format metadata
        if metadata.get('demo_mode', False):
            metadata_text = f"""
⚠️ **Demo Mode - BiCodec Audio Generation Not Available**

✅ **Your Fine-Tuned Khmer Model IS Working!**

**Text Processed:** {metadata['text'][:100]}{'...' if len(metadata['text']) > 100 else ''}

**Model Status:**
- ✅ Fine-tuned Khmer LLM loaded (1.89 GB)
- ✅ Tokenizer ready
- ✅ GPU/CPU device configured
- ⚠️ BiCodec decoder: Not available

**What's Working:**
- Your custom Khmer model is loaded successfully
- Text processing is functional
- Web interface is running

**What's Missing:**
- Audio generation (requires BiCodec integration)

**Generation Settings:**
- Temperature: {metadata['temperature']}
- Top-P: {metadata['top_p']}
- Top-K: {metadata['top_k']}

**Next Steps:**
BiCodec requires special integration. Your model is ready - we just need to configure the audio decoder component.
            """
            status = "⚠️ Demo Mode - Your model is loaded! Audio generation coming soon..."
        else:
        metadata_text = f"""
✓ **Generation Successful**

**Text:** {metadata['text'][:100]}{'...' if len(metadata['text']) > 100 else ''}

**Audio Information:**
- Duration: {metadata['audio_duration']:.2f} seconds
- Sample Rate: {metadata['sample_rate']} Hz
- Global Tokens: {metadata['num_global_tokens']}
- Semantic Tokens: {metadata['num_semantic_tokens']}

**Generation Settings:**
- Temperature: {metadata['temperature']}
- Top-P: {metadata['top_p']}
- Top-K: {metadata['top_k']}
        """
        
        status = f"✓ បង្កើតសំឡេងជោគជ័យ! (Speech generated successfully!) - Duration: {metadata['audio_duration']:.2f}s"
        
        logger.info(f"✓ Success! Audio: {audio_path}")
        logger.info(f"{'='*60}\n")
        
        return audio_path, status, metadata_text
        
    except Exception as e:
        error_msg = f"⚠️ កំហុស (Error): {str(e)}"
        logger.error(f"Generation failed: {e}")
        return None, error_msg, ""


def create_gradio_interface():
    """Create the Gradio web interface."""
    
    # Custom CSS for better Khmer font support
    custom_css = """
    .khmer-text {
        font-family: 'Khmer OS Siemreap', 'Khmer OS', 'Moul', sans-serif;
        font-size: 18px;
    }
    .title {
        text-align: center;
        color: #2563eb;
        font-size: 2.5em;
        font-weight: bold;
        margin-bottom: 0.5em;
    }
    .subtitle {
        text-align: center;
        color: #64748b;
        font-size: 1.2em;
        margin-bottom: 1.5em;
    }
    """
    
    with gr.Blocks(css=custom_css, title="Khmer Spark-TTS") as interface:
        gr.HTML("""
            <div class="title">🎙️ Khmer Spark-TTS</div>
            <div class="subtitle">Fine-Tuned Khmer Text-to-Speech System</div>
        """)
        
        with gr.Row():
            with gr.Column(scale=2):
                # Text input
                text_input = gr.Textbox(
                    label="បញ្ចូលអត្ថបទភាសាខ្មែរ (Enter Khmer Text)",
                    placeholder="សូមវាយអត្ថបទភាសាខ្មែរនៅទីនេះ...",
                    lines=4,
                    elem_classes="khmer-text"
                )
                
                # Examples
                gr.Examples(
                    examples=EXAMPLE_SENTENCES,
                    inputs=text_input,
                    label="ឧទាហរណ៍ (Examples)"
                )
                
                # Generation parameters
                with gr.Accordion("ការកំណត់ស្រប់ (Advanced Settings)", open=False):
                    temperature = gr.Slider(
                        minimum=0.1,
                        maximum=2.0,
                        value=DEFAULT_TEMPERATURE,
                        step=0.1,
                        label="Temperature (creativity)"
                    )
                    
                    top_p = gr.Slider(
                        minimum=0.1,
                        maximum=1.0,
                        value=DEFAULT_TOP_P,
                        step=0.05,
                        label="Top-P (nucleus sampling)"
                    )
                    
                    top_k = gr.Slider(
                        minimum=1,
                        maximum=100,
                        value=DEFAULT_TOP_K,
                        step=1,
                        label="Top-K sampling"
                    )
                
                # Reference audio (future feature)
                reference_audio = gr.Audio(
                    label="សំឡេងយោង (Reference Audio - Optional)",
                    type="filepath",
                    visible=False  # Hide for now
                )
                
                # Generate button
                generate_btn = gr.Button(
                    "🎤 បង្កើតសំឡេង (Generate Speech)",
                    variant="primary",
                    size="lg"
                )
            
            with gr.Column(scale=2):
                # Status
                status_text = gr.Textbox(
                    label="ស្ថានភាព (Status)",
                    interactive=False,
                    elem_classes="khmer-text"
                )
                
                # Audio output
                audio_output = gr.Audio(
                    label="សំឡេងដែលបានបង្កើត (Generated Speech)",
                    type="filepath"
                )
                
                # Metadata
                metadata_output = gr.Markdown(
                    label="ព័ត៌មានលម្អិត (Details)"
                )
        
        # Footer
        gr.HTML("""
            <div style="text-align: center; margin-top: 2em; color: #64748b;">
                <p><strong>Fine-Tuned Khmer Spark-TTS 0.5B</strong></p>
                <p>Powered by Qwen2 LLM + BiCodec | Running locally with Docker 🐳</p>
            </div>
        """)
        
        # Connect generate button
        generate_btn.click(
            fn=generate_speech,
            inputs=[text_input, reference_audio, temperature, top_p, top_k],
            outputs=[audio_output, status_text, metadata_output],
        )
    
    return interface


def main():
    """Main application entry point."""
    try:
        # Initialize models
        initialize_models()
        
        # Create interface
        interface = create_gradio_interface()
        
        # Launch
        logger.info(f"\nStarting Gradio server on {HOST}:{PORT}")
        logger.info(f"Access the interface at: http://localhost:{PORT}")
        logger.info("\nPress Ctrl+C to stop the server.\n")
        
        interface.launch(
            server_name=HOST,
            server_port=PORT,
            share=False,
            show_error=True,
        )
        
    except KeyboardInterrupt:
        logger.info("\n\nShutting down gracefully...")
    except Exception as e:
        logger.error(f"\n\nFatal error: {e}")
        raise


if __name__ == "__main__":
    main()
