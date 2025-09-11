#!/usr/bin/env python3
"""
Simple test script to check if backend dependencies work
"""

try:
    print("Testing imports...")
    
    # Test FastAPI
    from fastapi import FastAPI
    print("✅ FastAPI imported successfully")
    
    # Test OpenCV
    import cv2
    print("✅ OpenCV imported successfully")
    
    # Test TensorFlow
    import tensorflow as tf
    print(f"✅ TensorFlow imported successfully (version: {tf.__version__})")
    
    # Test other dependencies
    import numpy as np
    import pandas as pd
    from PIL import Image
    import spotipy
    print("✅ All other dependencies imported successfully")
    
    # Test a simple FastAPI app
    app = FastAPI()
    
    @app.get("/")
    def read_root():
        return {"Hello": "World"}
    
    print("✅ FastAPI app created successfully")
    
    # Test emotion detector imports
    from models.emotion_detector import EmotionDetector
    print("✅ EmotionDetector imported successfully")
    
    # Test Spotify client imports  
    from spotify.spotify_client import SpotifyClient
    print("✅ SpotifyClient imported successfully")
    
    print("\n🎉 All backend components are working!")
    print("The issue might be with the server startup or port binding.")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ General error: {e}")

print("\n💡 Try starting the server manually with:")
print("python -m uvicorn main:app --host localhost --port 8000")
