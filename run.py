#!/usr/bin/env python3
'''
Medical Report Analyzer - Entry Point
Run this file to start the application
'''

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Create necessary directories
os.makedirs("data/uploads", exist_ok=True)
os.makedirs("data/database", exist_ok=True)
os.makedirs("data/vector_store", exist_ok=True)

# Check if Ollama is running
import subprocess
import time

def check_ollama():
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if "llama3.2" not in result.stdout:
            print("⚠️  Llama 3.2 not found. Installing...")
            subprocess.run(["ollama", "pull", "llama3.2"])
        return True
    except Exception as e:
        print(f"❌ Error: Ollama is not running!")
        print(f"   Please install and start Ollama from https://ollama.ai")
        return False

if __name__ == "__main__":
    print("🏥 Starting Medical Report Analyzer...")
    
    if check_ollama():
        print("✅ Ollama is running")
        print("🚀 Launching Streamlit app...")
        os.system("streamlit run frontend/app.py")
    else:
        print("\\n📖 Setup Instructions:")
        print("   1. Install Ollama: https://ollama.ai/download")
        print("   2. Run: ollama pull llama3.2")
        print("   3. Run this script again")