from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import cv2
import numpy as np
import base64
import tensorflow as tf
from tensorflow import keras
import os
from typing import Dict, List, Optional
import logging
from datetime import datetime
import io
from PIL import Image

from models.emotion_detector import EmotionDetector
from spotify.spotify_client import SpotifyClient

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Emotion Detection & Spotify Integration API",
    description="Real-time emotion detection with Spotify music recommendations",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances
emotion_detector = EmotionDetector()
spotify_client = SpotifyClient()

@app.on_event("startup")
async def startup_event():
    """Initialize models and services on startup"""
    try:
        logger.info("Loading emotion detection model...")
        emotion_detector.load_model()
        
        logger.info("Initializing Spotify client...")
        await spotify_client.initialize()
        
        logger.info("API startup completed successfully")
    except Exception as e:
        logger.error(f"Error during startup: {e}")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Emotion Detection API is running",
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "api_status": "healthy",
        "model_loaded": emotion_detector.is_model_loaded(),
        "spotify_connected": spotify_client.is_authenticated(),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/detect-emotion")
async def detect_emotion(file: UploadFile = File(...)):
    """
    Detect emotion from uploaded image
    
    Args:
        file: Image file (jpg, png, etc.)
    
    Returns:
        JSON with detected emotion and confidence
    """
    try:
        # Validate file type
        if not file.content_type.startswith('image/'):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image file
        contents = await file.read()
        
        # Convert to PIL Image
        image = Image.open(io.BytesIO(contents))
        
        # Convert to OpenCV format
        opencv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
        
        # Detect faces and emotions
        results = emotion_detector.detect_emotion_from_image(opencv_image)
        
        if not results:
            return JSONResponse(
                status_code=200,
                content={
                    "status": "no_face_detected",
                    "message": "No faces detected in the image",
                    "faces": []
                }
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "faces": results,
                "total_faces": len(results)
            }
        )
        
    except Exception as e:
        logger.error(f"Error in emotion detection: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing image: {str(e)}")

@app.post("/detect-emotion-frame")
async def detect_emotion_frame(data: Dict):
    """
    Detect emotion from base64 encoded frame (for webcam)
    
    Args:
        data: Dictionary with 'image' key containing base64 encoded image
    
    Returns:
        JSON with detected emotion and confidence
    """
    try:
        # Decode base64 image
        image_data = data.get('image', '')
        if not image_data:
            raise HTTPException(status_code=400, detail="No image data provided")
        
        # Remove data URL prefix if present
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        # Decode base64
        image_bytes = base64.b64decode(image_data)
        
        # Convert to OpenCV image
        nparr = np.frombuffer(image_bytes, np.uint8)
        opencv_image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if opencv_image is None:
            raise HTTPException(status_code=400, detail="Invalid image data")
        
        # Detect emotions
        results = emotion_detector.detect_emotion_from_image(opencv_image)
        
        if not results:
            return JSONResponse(
                status_code=200,
                content={
                    "status": "no_face_detected",
                    "message": "No faces detected in the frame",
                    "faces": []
                }
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "faces": results,
                "total_faces": len(results)
            }
        )
        
    except Exception as e:
        logger.error(f"Error in frame emotion detection: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing frame: {str(e)}")

@app.get("/recommendations/{emotion}")
async def get_recommendations(
    emotion: str, 
    limit: int = 10,
    market: str = "US"
):
    """
    Get Spotify track recommendations based on detected emotion
    
    Args:
        emotion: Detected emotion (happy, sad, angry, etc.)
        limit: Number of tracks to return (default: 10)
        market: Spotify market/country code (default: US)
    
    Returns:
        JSON with recommended tracks
    """
    try:
        # Validate emotion
        valid_emotions = ['happy', 'sad', 'angry', 'fear', 'surprise', 'disgust', 'neutral']
        if emotion.lower() not in valid_emotions:
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid emotion. Must be one of: {', '.join(valid_emotions)}"
            )
        
        # Get recommendations from Spotify
        recommendations = await spotify_client.get_recommendations_by_emotion(
            emotion.lower(), 
            limit=limit,
            market=market
        )
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "emotion": emotion.lower(),
                "tracks": recommendations,
                "total_tracks": len(recommendations)
            }
        )
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting recommendations: {str(e)}")

@app.get("/genres")
async def get_available_genres():
    """Get available Spotify genres"""
    try:
        genres = await spotify_client.get_available_genres()
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "genres": genres
            }
        )
    except Exception as e:
        logger.error(f"Error getting genres: {e}")
        raise HTTPException(status_code=500, detail=f"Error getting genres: {str(e)}")

@app.get("/emotion-mapping")
async def get_emotion_mapping():
    """Get the emotion to genre mapping"""
    mapping = spotify_client.get_emotion_genre_mapping()
    return JSONResponse(
        status_code=200,
        content={
            "status": "success",
            "emotion_mapping": mapping
        }
    )

@app.post("/feedback")
async def submit_feedback(data: Dict):
    """
    Submit user feedback for recommendation quality
    
    Args:
        data: Dictionary with emotion, track_id, and rating
    """
    try:
        emotion = data.get('emotion')
        track_id = data.get('track_id')
        rating = data.get('rating')  # 1-5 scale
        
        if not all([emotion, track_id, rating]):
            raise HTTPException(
                status_code=400, 
                detail="Missing required fields: emotion, track_id, rating"
            )
        
        # Log feedback (in production, save to database)
        logger.info(f"Feedback received - Emotion: {emotion}, Track: {track_id}, Rating: {rating}")
        
        return JSONResponse(
            status_code=200,
            content={
                "status": "success",
                "message": "Feedback submitted successfully"
            }
        )
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=8000, 
        reload=True,
        log_level="info"
    )
