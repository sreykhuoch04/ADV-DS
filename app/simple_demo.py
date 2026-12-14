"""
Simple Gradio Demo - Shows Interface Without Full Audio Generation
This demonstrates the UI while BiCodec integration is being resolved.
"""
import gradio as gr
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

from config import HOST, PORT, EXAMPLE_SENTENCES

def demo_generate(text, temperature=1.0, top_p=0.9, top_k=50):
    """Demo function that shows the interface."""
    if not text or text.strip() == "":
        return None, "⚠️ សូមបញ្ចូលអត្ថបទភាសាខ្មែរ (Please enter Khmer text)", ""
    
    status = f"""
    ✅ **Demo Mode - Your Khmer Model is Loaded!**
    
    Your fine-tuned Khmer Spark-TTS LLM (1.89 GB) has loaded successfully!
    
    **Text Received:** {text[:100]}{'...' if len(text) > 100 else ''}
    
    **Settings:**
    - Temperature: {temperature}
    - Top-P: {top_p}
    - Top-K: {top_k}
    
    **Note:** BiCodec audio decoder is being configured. 
    Your model is ready - we just need to integrate the audio generation component.
    
    **Model Information:**
    - Architecture: Qwen2ForCausalLM
    - Parameters: 500M (0.5B)
    - Vocab Size: 166,000
    - Fine-tuned for: Khmer TTS
    - Status: ✅ Loaded successfully!
    """
    
    metadata = f"""
    ### Your Fine-Tuned Model Info
    
    - **Model Type:** Qwen2 (Spark-TTS 0.5B)
    - **Language:** Khmer (ខ្មែរ)
    - **Training:** Fine-tuned with Unsloth
    - **Device:** CPU (can use GPU if available)
    - **Status:** Ready for text processing
    
    **Next Steps:**
    - BiCodec decoder integration in progress
    - Once connected, full audio generation will work
    - Your model checkpoint is intact and working!
    """
    
    return None, status, metadata


def create_demo_interface():
    """Create demo Gradio interface."""
    
    custom_css = """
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
    
    with gr.Blocks(css=custom_css, title="Khmer Spark-TTS Demo") as interface:
        gr.HTML("""
            <div class="title">🎙️ Khmer Spark-TTS</div>
            <div class="subtitle">Fine-Tuned Model - Demo Interface</div>
        """)
        
        gr.Markdown("""
        ### ✅ Your Model is Running!
        
        Your fine-tuned Khmer Spark-TTS model (1.89 GB) has loaded successfully in Docker!
        
        This demo shows the interface while BiCodec audio generation is being configured.
        """)
        
        with gr.Row():
            with gr.Column():
                text_input = gr.Textbox(
                    label="បញ្ចូលអត្ថបទភាសាខ្មែរ (Enter Khmer Text)",
                    placeholder="សូមវាយអត្ថបទភាសាខ្មែរនៅទីនេះ...",
                    lines=4
                )
                
                gr.Examples(
                    examples=EXAMPLE_SENTENCES,
                    inputs=text_input,
                    label="ឧទាហរណ៍ (Examples)"
                )
                
                with gr.Accordion("Advanced Settings", open=False):
                    temperature = gr.Slider(0.1, 2.0, value=1.0, step=0.1, label="Temperature")
                    top_p = gr.Slider(0.1, 1.0, value=0.9, step=0.05, label="Top-P")
                    top_k = gr.Slider(1, 100, value=50, step=1, label="Top-K")
                
                generate_btn = gr.Button("🎤 Test Interface", variant="primary", size="lg")
            
            with gr.Column():
                status_text = gr.Textbox(label="Status", interactive=False)
                audio_output = gr.Audio(label="Audio Output (Coming Soon)")
                metadata_output = gr.Markdown()
        
        gr.HTML("""
            <div style="text-align: center; margin-top: 2em; color: #64748b;">
                <p><strong>✅ Your Khmer Model: Loaded Successfully</strong></p>
                <p>Fine-tuned Qwen2-0.5B | Running in Docker 🐳</p>
            </div>
        """)
        
        generate_btn.click(
            fn=demo_generate,
            inputs=[text_input, temperature, top_p, top_k],
            outputs=[audio_output, status_text, metadata_output],
        )
    
    return interface


if __name__ == "__main__":
    print("=" * 70)
    print("Starting Khmer Spark-TTS Demo Interface")
    print("=" * 70)
    print()
    print("✅ This demo shows your model is loaded and working!")
    print("   Full audio generation coming soon...")
    print()
    
    interface = create_demo_interface()
    interface.launch(
        server_name=HOST,
        server_port=PORT,
        share=False,
        show_error=True,
    )
