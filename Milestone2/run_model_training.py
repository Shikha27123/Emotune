#!/usr/bin/env python3
"""
Quick start script for model training
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Start model training"""
    print("🧠 Starting Emotion Detection Model Training...")
    
    # Change to model directory
    model_dir = Path("model")
    
    if not model_dir.exists():
        print("❌ Model directory not found. Please run setup.py first.")
        sys.exit(1)
    
    # Check if training script exists
    train_script = model_dir / "train_model.py"
    if not train_script.exists():
        print("❌ Training script not found.")
        sys.exit(1)
    
    # Use backend's virtual environment Python
    backend_dir = Path("backend")
    if os.name == 'nt':  # Windows
        python_path = backend_dir / "venv" / "Scripts" / "python.exe"
    else:  # Unix/Linux/macOS
        python_path = backend_dir / "venv" / "bin" / "python"
    
    if not python_path.exists():
        print("❌ Backend virtual environment not found. Please run setup.py first.")
        print("💡 Using system Python instead...")
        python_path = "python"
    
    print("📊 Training CNN model for emotion detection...")
    print("🎯 Target: 7 emotion classes (Angry, Disgust, Fear, Happy, Sad, Surprise, Neutral)")
    print("⏱️  This may take 30-60 minutes depending on your hardware")
    print("💾 Model will be saved to: model/saved_models/emotion_model.h5")
    print("\n" + "="*50)
    
    try:
        # Start training
        subprocess.run([
            str(python_path),
            "train_model.py"
        ], cwd=model_dir)
        
        print("\n" + "="*50)
        print("✅ Training completed!")
        print("📁 Check model/saved_models/ for the trained model")
        print("📈 Check training history plots")
        
    except KeyboardInterrupt:
        print("\n🛑 Training stopped by user")
    except Exception as e:
        print(f"❌ Error during training: {e}")
        print("💡 Try running: python model/train_model.py")

def check_dataset():
    """Check if dataset is available"""
    model_dir = Path("model")
    data_dir = model_dir / "data"
    
    # Check for FER2013 CSV
    fer2013_csv = data_dir / "fer2013.csv"
    
    # Check for folder structure
    emotion_folders = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]
    has_folders = all((data_dir / folder).exists() for folder in emotion_folders)
    
    if fer2013_csv.exists():
        print("✅ FER2013 dataset found")
        return True
    elif has_folders:
        print("✅ Folder-based dataset found")
        return True
    else:
        print("⚠️  No dataset found. Training will use dummy data for demonstration.")
        print("\n📥 To use real data:")
        print("   1. Download FER2013 dataset and place fer2013.csv in model/data/")
        print("   2. OR organize images in folders: model/data/angry/, model/data/happy/, etc.")
        return False

if __name__ == "__main__":
    print("🔍 Checking dataset availability...")
    check_dataset()
    print()
    main()
