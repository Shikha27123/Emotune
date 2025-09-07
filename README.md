# Emotion Detection & Spotify Integration

A comprehensive real-time emotion detection system that captures emotions from webcam feed or uploaded images and recommends Spotify music based on detected emotions. This project implements Milestone 2 and 3 requirements with full integration between CNN-based emotion detection and Spotify Web API.

## 🎯 Features

### Core Functionality
- **Real-time Emotion Detection**: Live webcam feed emotion recognition with 5-10 FPS
- **Image Upload Detection**: Upload and analyze images for emotion detection
- **CNN Model**: Custom trained model for 7 emotion classes (Angry, Disgust, Fear, Happy, Sad, Surprise, Neutral)
- **Spotify Integration**: Dynamic music recommendations based on detected emotions
- **Modern UI**: React-based frontend with Material-UI components

### Advanced Features
- **Face Detection**: OpenCV-based face detection with bounding box overlay
- **Emotion Confidence**: Real-time confidence scoring for predictions
- **Music Preview**: 30-second track previews with audio controls
- **Responsive Design**: Works on desktop and mobile devices
- **Performance Optimization**: Emotion smoothing and API caching
- **Error Handling**: Graceful fallbacks and user-friendly error messages

## 📁 Project Structure

```
infosysProject2/
├── backend/                    # FastAPI backend server
│   ├── main.py                # Main API server with endpoints
│   ├── models/
│   │   └── emotion_detector.py # CNN emotion detection logic
│   ├── spotify/
│   │   └── spotify_client.py   # Spotify Web API integration
│   ├── requirements.txt       # Python dependencies
│   └── env_example.txt       # Environment variables template
├── frontend/                  # React frontend application
│   ├── src/
│   │   ├── components/       # React components
│   │   │   ├── WebcamDetection.js
│   │   │   ├── ImageUpload.js
│   │   │   ├── EmotionDisplay.js
│   │   │   └── MusicPlayer.js
│   │   ├── services/
│   │   │   └── ApiService.js  # Backend API integration
│   │   ├── App.js            # Main application component
│   │   └── index.js          # React entry point
│   ├── public/
│   └── package.json          # Node.js dependencies
├── model/                     # CNN model training
│   ├── train_model.py        # Complete model training pipeline
│   ├── data_preprocessing.py # Data loading and preprocessing
│   └── saved_models/         # Trained model storage
├── setup.py                  # Automated project setup
├── run_backend.py           # Backend quick start script
├── run_frontend.py          # Frontend quick start script
├── run_model_training.py    # Model training quick start
├── test_system.py           # End-to-end system testing
└── README.md                # This file
```

## 🚀 Quick Start

### 1. Automated Setup
```bash
python setup.py
```
This will:
- Create Python virtual environment
- Install all dependencies
- Set up directory structure
- Create environment file template

### 2. Configure Spotify API
1. Visit [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
2. Create a new app
3. Get your Client ID and Client Secret
4. Update `backend/.env` with your credentials:
```
SPOTIFY_CLIENT_ID=your_client_id_here
SPOTIFY_CLIENT_SECRET=your_client_secret_here
```

### 3. Train Model (Optional)
```bash
python run_model_training.py
```
Note: The system includes a dummy model for testing without training data.

### 4. Start Backend Server
```bash
python run_backend.py
```
Backend will be available at: http://localhost:8000

### 5. Start Frontend (New Terminal)
```bash
python run_frontend.py
```
Frontend will be available at: http://localhost:3000

### 6. Test System
```bash
python test_system.py
```

## 📋 Manual Setup Instructions

### Backend Setup
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
python main.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

### Model Training
```bash
cd model
python train_model.py
```

## 🎵 Emotion-Music Mapping

The system maps detected emotions to specific music genres and audio features:

- **Happy** → Pop, Dance, Funk (High valence, energetic)
- **Sad** → Acoustic, Indie, Folk (Low valence, mellow)
- **Angry** → Rock, Metal, Punk (High energy, aggressive)
- **Fear** → Ambient, Classical (Low energy, calming)
- **Surprise** → Electronic, EDM (Dynamic, varied)
- **Disgust** → Alternative, Grunge (Mid-energy)
- **Neutral** → Pop, Indie (Balanced characteristics)

## 🛠 Tech Stack

### Backend
- **FastAPI**: High-performance API framework
- **OpenCV**: Computer vision and face detection
- **TensorFlow/Keras**: Deep learning and CNN model
- **Spotipy**: Spotify Web API integration
- **Uvicorn**: ASGI server

### Frontend
- **React 18**: Modern UI framework
- **Material-UI**: Google Material Design components
- **React-Webcam**: Webcam access and capture
- **Framer Motion**: Smooth animations
- **Axios**: HTTP client for API calls

### Machine Learning
- **TensorFlow/Keras**: CNN model architecture
- **NumPy/Pandas**: Data processing and manipulation
- **OpenCV**: Image preprocessing and face detection
- **Scikit-learn**: Model evaluation metrics

## 📊 API Endpoints

### Emotion Detection
- `POST /detect-emotion` - Upload image for emotion analysis
- `POST /detect-emotion-frame` - Analyze base64 encoded frame

### Music Recommendations
- `GET /recommendations/{emotion}` - Get Spotify tracks by emotion
- `GET /emotion-mapping` - Get emotion-to-genre mappings
- `GET /genres` - Get available Spotify genres

### System
- `GET /health` - System health check
- `GET /` - API status

Full API documentation available at: http://localhost:8000/docs

## 🧪 Testing

### End-to-End Testing
```bash
python test_system.py
```

### Manual Testing Checklist
- [ ] Webcam detection starts and shows emotion overlay
- [ ] Image upload detects faces and emotions
- [ ] Music recommendations load for detected emotions
- [ ] Audio preview plays correctly
- [ ] Track switching works smoothly
- [ ] Error handling displays appropriate messages

## 🎯 Milestone 2 & 3 Compliance

### ✅ Milestone 2 Deliverables
- [x] Trained CNN model (emotion_model.h5)
- [x] Real-time emotion detection from webcam
- [x] Image upload emotion detection functional
- [x] Backend APIs: /detect-emotion and /recommendations
- [x] Spotify integration working

### ✅ Milestone 3 Deliverables
- [x] Integrated frontend and backend for webcam and uploaded images
- [x] Real-time emotion detection with confidence smoothing
- [x] Spotify recommendations displayed with music preview
- [x] Polished UI: responsive, smooth, and user-friendly
- [x] Performance optimization: prediction smoothing, API caching
- [x] Tested workflow with both webcam and uploaded images

## 🔧 Configuration

### Environment Variables
```bash
# Spotify API (Required for music recommendations)
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret

# Optional Database
DATABASE_URL=sqlite:///./emotion_detection.db
```

### Model Training Data
Place training data in one of these formats:
- `model/data/fer2013.csv` (FER2013 dataset)
- `model/data/emotion_folders/` (organized by emotion)

## 🚨 Troubleshooting

### Common Issues

**Backend won't start:**
- Check Python version (3.8+ required)
- Ensure virtual environment is activated
- Install dependencies: `pip install -r requirements.txt`

**Frontend won't start:**
- Check Node.js installation
- Run `npm install` in frontend directory
- Check port 3000 availability

**No webcam access:**
- Grant browser camera permissions
- Check browser compatibility (Chrome/Firefox recommended)
- Ensure webcam is not used by other applications

**No music recommendations:**
- Verify Spotify credentials in `.env`
- Check internet connectivity
- Review backend logs for API errors

**Model not found:**
- Run model training: `python run_model_training.py`
- Or use dummy model (automatically created)

### Performance Optimization
- Reduce webcam detection FPS for slower systems
- Use smaller image uploads for faster processing
- Enable emotion prediction smoothing
- Cache Spotify recommendations

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## 📄 License

This project is created for educational purposes as part of the Infosys internship program.

## 🎉 Acknowledgments

- FER2013 dataset for emotion recognition training
- Spotify Web API for music recommendations
- OpenCV community for computer vision tools
- React and Material-UI teams for frontend frameworks
