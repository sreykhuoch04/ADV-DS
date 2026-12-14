"""
Run Khmer Spark-TTS locally without Docker.
Install requirements first: pip install -r requirements.txt
"""
import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Set environment variables
os.environ['MODEL_PATH'] = os.path.join(os.path.dirname(__file__), 'model')
os.environ['OUTPUT_PATH'] = os.path.join(os.path.dirname(__file__), 'outputs')
os.environ['HOST'] = '0.0.0.0'
os.environ['PORT'] = '7860'
os.environ['DEVICE'] = 'auto'

# Import and run main application
from app.main import main

if __name__ == "__main__":
    print("=" * 70)
    print("Starting Khmer Spark-TTS locally (without Docker)")
    print("=" * 70)
    print()
    main()
