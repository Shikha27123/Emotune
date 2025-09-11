import React from 'react';
import {
  Box,
  Typography,
  Paper,
  LinearProgress,
  Chip,
  CircularProgress
} from '@mui/material';
import { motion, AnimatePresence } from 'framer-motion';
import ApiService from '../services/ApiService';

const EmotionDisplay = ({ emotion, isLoading }) => {
  // Get emotion confidence as percentage
  const getConfidencePercentage = () => {
    return emotion ? Math.round(emotion.confidence * 100) : 0;
  };

  // Get confidence color based on value
  const getConfidenceColor = (confidence) => {
    if (confidence >= 80) return 'success';
    if (confidence >= 60) return 'warning';
    return 'error';
  };

  // Format time since detection
  const getTimeSince = () => {
    if (!emotion?.timestamp) return '';
    
    const now = new Date();
    const diff = Math.floor((now - emotion.timestamp) / 1000);
    
    if (diff < 60) return `${diff}s ago`;
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    return `${Math.floor(diff / 3600)}h ago`;
  };

  return (
    <Paper 
      sx={{ 
        p: 3, 
        height: '500px',
        display: 'flex',
        flexDirection: 'column',
        background: 'linear-gradient(135deg, rgba(29, 185, 84, 0.05) 0%, rgba(25, 20, 20, 0.05) 100%)'
      }}
    >
      <Typography variant="h5" gutterBottom>
        Current Emotion
      </Typography>

      <Box sx={{ flexGrow: 1, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
        <AnimatePresence mode="wait">
          {isLoading ? (
            // Loading State
            <motion.div
              key="loading"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              style={{ textAlign: 'center' }}
            >
              <CircularProgress size={60} color="primary" />
              <Typography variant="body1" sx={{ mt: 2 }}>
                Analyzing emotion...
              </Typography>
            </motion.div>
          ) : emotion ? (
            // Emotion Detected
            <motion.div
              key={emotion.emotion}
              initial={{ opacity: 0, y: 20, scale: 0.9 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -20, scale: 0.9 }}
              transition={{ duration: 0.4, ease: "easeOut" }}
            >
              {/* Emotion Emoji and Name */}
              <Box sx={{ textAlign: 'center', mb: 3 }}>
                <motion.div
                  animate={{ 
                    scale: [1, 1.1, 1],
                    rotate: [0, 5, -5, 0]
                  }}
                  transition={{ 
                    duration: 2,
                    repeat: Infinity,
                    repeatType: "reverse"
                  }}
                >
                  <Typography 
                    variant="h1" 
                    sx={{ 
                      fontSize: '5rem',
                      lineHeight: 1,
                      mb: 1
                    }}
                  >
                    {ApiService.getEmotionEmoji(emotion.emotion)}
                  </Typography>
                </motion.div>
                
                <Typography 
                  variant="h4" 
                  sx={{ 
                    fontWeight: 'bold',
                    color: ApiService.getEmotionColor(emotion.emotion),
                    textTransform: 'capitalize',
                    mb: 1
                  }}
                >
                  {emotion.emotion}
                </Typography>

                <Chip
                  label={`${getConfidencePercentage()}% confident`}
                  color={getConfidenceColor(getConfidencePercentage())}
                  sx={{ 
                    fontSize: '1rem',
                    fontWeight: 'bold',
                    px: 2,
                    py: 1
                  }}
                />
              </Box>

              {/* Confidence Bar */}
              <Box sx={{ mb: 3 }}>
                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                  <Typography variant="body2" color="text.secondary">
                    Confidence Level
                  </Typography>
                  <Typography variant="body2" fontWeight="bold">
                    {getConfidencePercentage()}%
                  </Typography>
                </Box>
                
                <motion.div
                  initial={{ width: 0 }}
                  animate={{ width: '100%' }}
                  transition={{ duration: 0.8, ease: "easeOut" }}
                >
                  <LinearProgress 
                    variant="determinate" 
                    value={getConfidencePercentage()}
                    color={getConfidenceColor(getConfidencePercentage())}
                    sx={{ 
                      height: 8, 
                      borderRadius: 1,
                      backgroundColor: 'grey.200'
                    }}
                  />
                </motion.div>
              </Box>

              {/* Additional Info */}
              <Box 
                sx={{ 
                  p: 2, 
                  backgroundColor: 'action.hover', 
                  borderRadius: 2,
                  textAlign: 'center'
                }}
              >
                <Typography variant="body2" color="text.secondary">
                  Detected {getTimeSince()}
                </Typography>
                
                {emotion.timestamp && (
                  <Typography variant="caption" color="text.secondary">
                    {emotion.timestamp.toLocaleTimeString()}
                  </Typography>
                )}
              </Box>

              {/* Emotion Description */}
              <Box sx={{ mt: 2, textAlign: 'center' }}>
                <Typography variant="body2" color="text.secondary">
                  {getEmotionDescription(emotion.emotion)}
                </Typography>
              </Box>
            </motion.div>
          ) : (
            // No Emotion Detected
            <motion.div
              key="no-emotion"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              style={{ textAlign: 'center' }}
            >
              <Typography variant="h1" sx={{ fontSize: '4rem', mb: 2, opacity: 0.5 }}>
                🤖
              </Typography>
              
              <Typography variant="h6" color="text.secondary" gutterBottom>
                No Emotion Detected
              </Typography>
              
              <Typography variant="body2" color="text.secondary">
                Start webcam detection or upload an image to analyze emotions
              </Typography>
            </motion.div>
          )}
        </AnimatePresence>
      </Box>

      {/* Emotion Guide */}
      {!emotion && !isLoading && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="caption" color="text.secondary" align="center" display="block">
            <strong>Supported Emotions:</strong><br />
            😊 Happy • 😢 Sad • 😠 Angry • 😨 Fear • 😲 Surprise • 🤢 Disgust • 😐 Neutral
          </Typography>
        </Box>
      )}
    </Paper>
  );
};

// Helper function to get emotion descriptions
const getEmotionDescription = (emotion) => {
  const descriptions = {
    happy: "Feeling joy, contentment, or satisfaction",
    sad: "Experiencing sorrow, disappointment, or melancholy", 
    angry: "Feeling irritation, frustration, or rage",
    fear: "Experiencing anxiety, worry, or apprehension",
    surprise: "Feeling amazement, wonder, or astonishment",
    disgust: "Experiencing revulsion, distaste, or aversion",
    neutral: "Displaying a calm, balanced emotional state"
  };
  
  return descriptions[emotion?.toLowerCase()] || "Unknown emotional state";
};

export default EmotionDisplay;
