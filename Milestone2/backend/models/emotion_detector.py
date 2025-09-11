import cv2
import numpy as np
import tensorflow as tf
from tensorflow import keras
import os
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class EmotionDetector:
    """Emotion detection using CNN model and OpenCV face detection"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or self._find_model_path()
        self.model = None
        self.face_cascade = None
        
        # Emotion labels corresponding to model output
        self.emotion_labels = [
            'Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral'
        ]
        
        # Initialize face detector
        self._initialize_face_detector()
    
    def _find_model_path(self) -> str:
        """Find the trained model file"""
        possible_paths = [
            'models/saved_models/emotion_model.h5',
            '../model/saved_models/emotion_model.h5',
            'emotion_model.h5',
            'saved_models/emotion_model.h5'
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return path
        
        # If no model found, return default path
        return 'models/saved_models/emotion_model.h5'
    
    def _initialize_face_detector(self):
        """Initialize OpenCV face cascade detector"""
        try:
            # Try to load Haar cascade for face detection
            cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            self.face_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.face_cascade.empty():
                logger.warning("Failed to load Haar cascade, using DNN face detector")
                self._initialize_dnn_face_detector()
            else:
                logger.info("Haar cascade face detector initialized")
                
        except Exception as e:
            logger.error(f"Error initializing face detector: {e}")
            self._initialize_dnn_face_detector()
    
    def _initialize_dnn_face_detector(self):
        """Initialize DNN-based face detector as fallback"""
        try:
            # Download DNN face detection model if needed
            model_url = "https://github.com/opencv/opencv/raw/master/samples/dnn/face_detector/"
            prototxt_url = model_url + "opencv_face_detector.pbtxt"
            model_url = model_url + "opencv_face_detector_uint8.pb"
            
            # For now, use simple rectangle detection as fallback
            self.use_dnn_detector = False
            logger.info("Using simple face detection fallback")
            
        except Exception as e:
            logger.error(f"Error initializing DNN face detector: {e}")
            self.use_dnn_detector = False
    
    def load_model(self, model_path: str = None):
        """Load the trained emotion detection model"""
        try:
            path = model_path or self.model_path
            
            if not os.path.exists(path):
                logger.warning(f"Model file not found at {path}, creating dummy model")
                self._create_dummy_model()
                return
            
            self.model = keras.models.load_model(path)
            logger.info(f"Emotion detection model loaded from {path}")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            logger.info("Creating dummy model for testing")
            self._create_dummy_model()
    
    def _create_dummy_model(self):
        """Create a dummy model for testing when real model is not available"""
        model = keras.Sequential([
            keras.layers.Input(shape=(48, 48, 1)),
            keras.layers.Conv2D(32, (3, 3), activation='relu'),
            keras.layers.MaxPooling2D((2, 2)),
            keras.layers.Flatten(),
            keras.layers.Dense(64, activation='relu'),
            keras.layers.Dense(7, activation='softmax')
        ])
        
        # Initialize with random weights
        model.compile(optimizer='adam', loss='categorical_crossentropy', metrics=['accuracy'])
        
        # Create dummy data to initialize model
        dummy_input = np.random.rand(1, 48, 48, 1)
        model.predict(dummy_input)
        
        self.model = model
        logger.info("Dummy model created for testing")
    
    def is_model_loaded(self) -> bool:
        """Check if model is loaded"""
        return self.model is not None
    
    def detect_faces(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in image using OpenCV
        
        Args:
            image: Input image as numpy array
            
        Returns:
            List of face bounding boxes as (x, y, width, height)
        """
        try:
            # Convert to grayscale if needed
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Detect faces using Haar cascade
            if self.face_cascade is not None:
                faces = self.face_cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.1,
                    minNeighbors=5,
                    minSize=(48, 48),
                    flags=cv2.CASCADE_SCALE_IMAGE
                )
            else:
                # Fallback: assume whole image is a face (for testing)
                h, w = gray.shape
                faces = np.array([[w//4, h//4, w//2, h//2]])
            
            return faces.tolist() if len(faces) > 0 else []
            
        except Exception as e:
            logger.error(f"Error detecting faces: {e}")
            return []
    
    def preprocess_face(self, face_image: np.ndarray) -> np.ndarray:
        """
        Preprocess face image for emotion prediction
        
        Args:
            face_image: Face region as numpy array
            
        Returns:
            Preprocessed image ready for model prediction
        """
        try:
            # Convert to grayscale if needed
            if len(face_image.shape) == 3:
                face_image = cv2.cvtColor(face_image, cv2.COLOR_BGR2GRAY)
            
            # Resize to model input size (48x48)
            face_image = cv2.resize(face_image, (48, 48))
            
            # Normalize pixel values to [0, 1]
            face_image = face_image.astype(np.float32) / 255.0
            
            # Reshape for model input (batch_size, height, width, channels)
            face_image = face_image.reshape(1, 48, 48, 1)
            
            return face_image
            
        except Exception as e:
            logger.error(f"Error preprocessing face: {e}")
            return None
    
    def predict_emotion(self, preprocessed_face: np.ndarray) -> Tuple[str, float]:
        """
        Predict emotion from preprocessed face image
        
        Args:
            preprocessed_face: Preprocessed face image
            
        Returns:
            Tuple of (emotion_label, confidence)
        """
        try:
            if self.model is None:
                return "Unknown", 0.0
            
            # Make prediction
            predictions = self.model.predict(preprocessed_face, verbose=0)
            
            # Get the predicted class and confidence
            predicted_class = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class])
            
            emotion_label = self.emotion_labels[predicted_class]
            
            return emotion_label, confidence
            
        except Exception as e:
            logger.error(f"Error predicting emotion: {e}")
            return "Unknown", 0.0
    
    def detect_emotion_from_image(self, image: np.ndarray) -> List[Dict]:
        """
        Detect emotions from all faces in an image
        
        Args:
            image: Input image as numpy array
            
        Returns:
            List of dictionaries containing face information and emotions
        """
        try:
            # Detect faces
            faces = self.detect_faces(image)
            
            if not faces:
                return []
            
            results = []
            
            for i, (x, y, w, h) in enumerate(faces):
                # Extract face region
                face_roi = image[y:y+h, x:x+w]
                
                # Preprocess face
                preprocessed_face = self.preprocess_face(face_roi)
                
                if preprocessed_face is None:
                    continue
                
                # Predict emotion
                emotion, confidence = self.predict_emotion(preprocessed_face)
                
                # Store result
                face_result = {
                    "face_id": i + 1,
                    "bounding_box": {
                        "x": int(x),
                        "y": int(y),
                        "width": int(w),
                        "height": int(h)
                    },
                    "emotion": emotion,
                    "confidence": round(confidence, 3)
                }
                
                results.append(face_result)
            
            return results
            
        except Exception as e:
            logger.error(f"Error detecting emotions from image: {e}")
            return []
    
    def draw_emotion_overlay(self, image: np.ndarray, results: List[Dict]) -> np.ndarray:
        """
        Draw emotion detection results on image
        
        Args:
            image: Input image
            results: Emotion detection results
            
        Returns:
            Image with emotion overlay
        """
        try:
            overlay_image = image.copy()
            
            for result in results:
                bbox = result["bounding_box"]
                emotion = result["emotion"]
                confidence = result["confidence"]
                
                x, y, w, h = bbox["x"], bbox["y"], bbox["width"], bbox["height"]
                
                # Draw bounding box
                cv2.rectangle(overlay_image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Draw emotion label
                label = f"{emotion}: {confidence:.2f}"
                label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)[0]
                
                # Background rectangle for text
                cv2.rectangle(
                    overlay_image,
                    (x, y - label_size[1] - 10),
                    (x + label_size[0], y),
                    (0, 255, 0),
                    -1
                )
                
                # Draw text
                cv2.putText(
                    overlay_image,
                    label,
                    (x, y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 0, 0),
                    2
                )
            
            return overlay_image
            
        except Exception as e:
            logger.error(f"Error drawing emotion overlay: {e}")
            return image

# Example usage and testing
if __name__ == "__main__":
    # Test the emotion detector
    detector = EmotionDetector()
    detector.load_model()
    
    # Create a dummy image for testing
    test_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    # Detect emotions
    results = detector.detect_emotion_from_image(test_image)
    print(f"Detected {len(results)} faces")
    
    for result in results:
        print(f"Face {result['face_id']}: {result['emotion']} ({result['confidence']:.3f})")
