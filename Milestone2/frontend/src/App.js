import React, { useState } from 'react';
import {
  ThemeProvider,
  createTheme,
  CssBaseline,
  Container,
  Typography,
  Box,
  Paper,
  Grid,
  AppBar,
  Toolbar,
  IconButton,
  Switch,
  FormControlLabel
} from '@mui/material';
import {
  Brightness4,
  Brightness7,
  MusicNote
} from '@mui/icons-material';
import { ToastContainer } from 'react-toastify';
import 'react-toastify/dist/ReactToastify.css';

import WebcamDetection from './components/WebcamDetection';
import ImageUpload from './components/ImageUpload';
import MusicPlayer from './components/MusicPlayer';
import EmotionDisplay from './components/EmotionDisplay';
import ApiService from './services/ApiService';

function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [currentEmotion, setCurrentEmotion] = useState(null);
  const [recommendations, setRecommendations] = useState([]);
  const [currentTrack, setCurrentTrack] = useState(null);
  const [isWebcamMode, setIsWebcamMode] = useState(true);
  const [isLoading, setIsLoading] = useState(false);

  // Create theme
  const theme = createTheme({
    palette: {
      mode: darkMode ? 'dark' : 'light',
      primary: {
        main: '#1DB954', // Spotify green
      },
      secondary: {
        main: '#191414', // Spotify black
      },
      background: {
        default: darkMode ? '#121212' : '#f5f5f5',
        paper: darkMode ? '#1e1e1e' : '#ffffff',
      },
    },
    typography: {
      fontFamily: '"Roboto", "Helvetica", "Arial", sans-serif',
      h4: {
        fontWeight: 600,
      },
      h6: {
        fontWeight: 500,
      },
    },
    shape: {
      borderRadius: 12,
    },
  });

  // Handle emotion detection results
  const handleEmotionDetected = async (emotionData) => {
    if (!emotionData || !emotionData.faces || emotionData.faces.length === 0) {
      setCurrentEmotion(null);
      setRecommendations([]); // Clear recommendations when no emotion detected
      setCurrentTrack(null);
      return;
    }

    // Get the emotion with highest confidence
    const bestFace = emotionData.faces.reduce((prev, current) =>
      (prev.confidence > current.confidence) ? prev : current
    );

    const newEmotion = {
      emotion: bestFace.emotion,
      confidence: bestFace.confidence,
      timestamp: new Date()
    };

    const isFirstDetection = !currentEmotion;
    const emotionChanged = currentEmotion && currentEmotion.emotion !== newEmotion.emotion;
    const confidenceChanged = currentEmotion && Math.abs(currentEmotion.confidence - newEmotion.confidence) > 0.2;
    const timeSinceLastFetch = currentEmotion ? (new Date() - currentEmotion.timestamp) > 5000 : true; // 5 second cooldown

    setCurrentEmotion(newEmotion);

    // Fetch music recommendations if:
    // 1. First detection (immediate response)
    // 2. Emotion changed
    // 3. Confidence changed significantly
    // 4. Enough time has passed since last fetch (prevent spam)
    if (isFirstDetection || emotionChanged || confidenceChanged || timeSinceLastFetch) {
      await fetchRecommendations(newEmotion.emotion);
    }
  };

  // Fetch Spotify recommendations
  const fetchRecommendations = async (emotion) => {
    try {
      setIsLoading(true);
      const tracks = await ApiService.getRecommendations(emotion);
      setRecommendations(tracks);
      
      // Auto-play first track if available
      if (tracks.length > 0) {
        setCurrentTrack(tracks[0]);
      }
    } catch (error) {
      console.error('Error fetching recommendations:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Handle track selection
  const handleTrackSelect = (track) => {
    setCurrentTrack(track);
  };

  // Toggle dark mode
  const handleThemeToggle = () => {
    setDarkMode(!darkMode);
  };

  // Toggle between webcam and upload mode
  const handleModeToggle = () => {
    setIsWebcamMode(!isWebcamMode);
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Box sx={{ flexGrow: 1, minHeight: '100vh' }}>
        {/* App Bar */}
        <AppBar position="static" elevation={0}>
          <Toolbar>
            <MusicNote sx={{ mr: 2 }} />
            <Typography variant="h6" component="div" sx={{ flexGrow: 1 }}>
              Emotion Detection & Music
            </Typography>
            
            <FormControlLabel
              control={
                <Switch
                  checked={isWebcamMode}
                  onChange={handleModeToggle}
                  color="default"
                />
              }
              label={isWebcamMode ? "Webcam" : "Upload"}
              sx={{ mr: 2 }}
            />
            
            <IconButton
              onClick={handleThemeToggle}
              color="inherit"
            >
              {darkMode ? <Brightness7 /> : <Brightness4 />}
            </IconButton>
          </Toolbar>
        </AppBar>

        {/* Main Content */}
        <Container maxWidth="xl" sx={{ mt: 4, mb: 4 }}>
          <Grid container spacing={3}>
            
            {/* Detection Panel */}
            <Grid item xs={12} md={8}>
              <Paper 
                sx={{ 
                  p: 3, 
                  height: '500px',
                  display: 'flex',
                  flexDirection: 'column',
                  background: 'linear-gradient(135deg, rgba(29, 185, 84, 0.1) 0%, rgba(25, 20, 20, 0.1) 100%)'
                }}
              >
                <Typography variant="h5" gutterBottom>
                  {isWebcamMode ? 'Live Emotion Detection' : 'Image Upload Detection'}
                </Typography>
                
                <Box sx={{ flexGrow: 1, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  {isWebcamMode ? (
                    <WebcamDetection onEmotionDetected={handleEmotionDetected} />
                  ) : (
                    <ImageUpload onEmotionDetected={handleEmotionDetected} />
                  )}
                </Box>
              </Paper>
            </Grid>

            {/* Emotion Display */}
            <Grid item xs={12} md={4}>
              <EmotionDisplay 
                emotion={currentEmotion}
                isLoading={isLoading}
              />
            </Grid>

            {/* Music Player */}
            <Grid item xs={12}>
              <MusicPlayer
                currentTrack={currentTrack}
                recommendations={recommendations}
                onTrackSelect={handleTrackSelect}
                emotion={currentEmotion?.emotion}
                isLoading={isLoading}
              />
            </Grid>

          </Grid>
        </Container>

        {/* Toast Notifications */}
        <ToastContainer
          position="bottom-right"
          autoClose={3000}
          hideProgressBar={false}
          newestOnTop={false}
          closeOnClick
          rtl={false}
          pauseOnFocusLoss
          draggable
          pauseOnHover
          theme={darkMode ? 'dark' : 'light'}
        />
      </Box>
    </ThemeProvider>
  );
}

export default App;
