import React, { useRef, useCallback, useState, useEffect } from 'react';
import Webcam from 'react-webcam';
import {
  Box,
  Button,
  Typography,
  CircularProgress,
  Alert,
  Paper,
  Switch,
  FormControlLabel
} from '@mui/material';
import {
  Videocam,
  VideocamOff,
  CameraAlt
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { toast } from 'react-toastify';

import ApiService from '../services/ApiService';

const WebcamDetection = ({ onEmotionDetected }) => {
  const webcamRef = useRef(null);
  const canvasRef = useRef(null);
  const intervalRef = useRef(null);

  const [isActive, setIsActive] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [fps, setFps] = useState(5); // Detection frequency
  const [showOverlay, setShowOverlay] = useState(true);
  const [detectionResults, setDetectionResults] = useState(null);
  const [frameCount, setFrameCount] = useState(0);

  // Webcam configuration
  const videoConstraints = {
    width: 640,
    height: 480,
    facingMode: "user"
  };

  // Draw emotion overlay on canvas
  const drawEmotionOverlay = useCallback((faces) => {
    if (!canvasRef.current || !webcamRef.current) return;

    const canvas = canvasRef.current;
    const video = webcamRef.current.video;

    if (!video) return;

    const ctx = canvas.getContext('2d');
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;

    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw face rectangles and labels
    faces.forEach((face) => {
      const { bounding_box, emotion, confidence } = face;
      const { x, y, width, height } = bounding_box;

      // Scale coordinates to canvas size
      const scaleX = canvas.width / 640;
      const scaleY = canvas.height / 480;

      const scaledX = x * scaleX;
      const scaledY = y * scaleY;
      const scaledWidth = width * scaleX;
      const scaledHeight = height * scaleY;

      // Draw bounding box
      ctx.strokeStyle = ApiService.getEmotionColor(emotion);
      ctx.lineWidth = 3;
      ctx.strokeRect(scaledX, scaledY, scaledWidth, scaledHeight);

      // Draw emotion label background
      const label = `${emotion}: ${(confidence * 100).toFixed(1)}%`;
      ctx.font = '16px Arial';
      const textMetrics = ctx.measureText(label);
      const textWidth = textMetrics.width;
      const textHeight = 20;

      ctx.fillStyle = ApiService.getEmotionColor(emotion);
      ctx.fillRect(scaledX, scaledY - textHeight - 5, textWidth + 10, textHeight + 5);

      // Draw emotion label text
      ctx.fillStyle = '#FFFFFF';
      ctx.fillText(label, scaledX + 5, scaledY - 8);
    });
  }, []);

  // Capture frame and analyze emotion
  const captureAndAnalyze = useCallback(async () => {
    if (!webcamRef.current) return;

    try {
      setIsLoading(true);

      // Capture image from webcam
      const imageSrc = webcamRef.current.getScreenshot();

      if (!imageSrc) {
        console.warn('Failed to capture frame');
        return;
      }

      // Send frame for analysis
      const result = await ApiService.detectEmotionFromFrame(imageSrc);

      setDetectionResults(result);
      setFrameCount(prev => prev + 1);

      // Notify parent component
      if (onEmotionDetected) {
        onEmotionDetected(result);
      }

      // Draw overlay if enabled
      if (showOverlay && result.faces && result.faces.length > 0) {
        drawEmotionOverlay(result.faces);
      }

    } catch (error) {
      console.error('Error analyzing frame:', error);
      setError(error.message);
    } finally {
      setIsLoading(false);
    }
  }, [onEmotionDetected, showOverlay, drawEmotionOverlay]);

  // Start emotion detection
  const startDetection = useCallback(async () => {
    if (!webcamRef.current) {
      setError('Webcam not available');
      return;
    }

    setIsActive(true);
    setError(null);
    setFrameCount(0);

    // Start detection loop
    intervalRef.current = setInterval(async () => {
      await captureAndAnalyze();
    }, 1000 / fps);

    toast.success('Real-time emotion detection started');
  }, [fps, captureAndAnalyze]);

  // Stop emotion detection
  const stopDetection = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }

    setIsActive(false);
    setIsLoading(false);
    setDetectionResults(null);

    toast.info('Emotion detection stopped');
  }, []);

  // Cleanup on unmount
  useEffect(() => {
    return () => {
      if (intervalRef.current) {
        clearInterval(intervalRef.current);
      }
    };
  }, []);

  // Handle webcam errors
  const handleWebcamError = useCallback((error) => {
    console.error('Webcam error:', error);
    setError('Failed to access webcam. Please check permissions.');
    setIsActive(false);
  }, []);

  return (
    <Box sx={{ width: '100%', height: '100%', position: 'relative' }}>
      {/* Webcam Container */}
      <Box
        sx={{
          position: 'relative',
          width: '100%',
          height: '400px',
          borderRadius: 2,
          overflow: 'hidden',
          backgroundColor: 'black',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center'
        }}
      >
        {/* Webcam */}
        <Webcam
          ref={webcamRef}
          audio={false}
          screenshotFormat="image/jpeg"
          videoConstraints={videoConstraints}
          onUserMediaError={handleWebcamError}
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover'
          }}
        />

        {/* Overlay Canvas */}
        {showOverlay && (
          <canvas
            ref={canvasRef}
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              width: '100%',
              height: '100%',
              pointerEvents: 'none'
            }}
          />
        )}

        {/* Loading Indicator */}
        {isLoading && (
          <Box
            sx={{
              position: 'absolute',
              top: 16,
              right: 16,
              display: 'flex',
              alignItems: 'center',
              backgroundColor: 'rgba(0,0,0,0.7)',
              borderRadius: 1,
              padding: 1
            }}
          >
            <CircularProgress size={20} color="primary" />
            <Typography variant="caption" sx={{ ml: 1, color: 'white' }}>
              Analyzing...
            </Typography>
          </Box>
        )}

        {/* Detection Status */}
        {isActive && detectionResults && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            style={{
              position: 'absolute',
              bottom: 16,
              left: 16,
              backgroundColor: 'rgba(0,0,0,0.8)',
              borderRadius: 8,
              padding: 8
            }}
          >
            <Typography variant="caption" sx={{ color: 'white' }}>
              Frames: {frameCount} | Faces: {detectionResults.total_faces || 0}
            </Typography>
          </motion.div>
        )}
      </Box>

      {/* Error Display */}
      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}

      {/* Controls */}
      <Box sx={{ mt: 2, display: 'flex', gap: 2, alignItems: 'center', flexWrap: 'wrap' }}>
        {/* Start/Stop Button */}
        <Button
          variant={isActive ? "outlined" : "contained"}
          color={isActive ? "error" : "primary"}
          onClick={isActive ? stopDetection : startDetection}
          startIcon={isActive ? <VideocamOff /> : <Videocam />}
          disabled={isLoading}
        >
          {isActive ? 'Stop Detection' : 'Start Detection'}
        </Button>

        {/* Single Frame Capture */}
        <Button
          variant="outlined"
          onClick={captureAndAnalyze}
          startIcon={<CameraAlt />}
          disabled={isActive || isLoading}
        >
          Capture Frame
        </Button>

        {/* Overlay Toggle */}
        <FormControlLabel
          control={
            <Switch
              checked={showOverlay}
              onChange={(e) => setShowOverlay(e.target.checked)}
              color="primary"
            />
          }
          label="Show Overlay"
        />

        {/* FPS Selector */}
        <FormControlLabel
          control={
            <select
              value={fps}
              onChange={(e) => setFps(Number(e.target.value))}
              style={{
                padding: '4px 8px',
                borderRadius: 4,
                border: '1px solid #ccc',
                backgroundColor: 'transparent'
              }}
            >
              <option value={1}>1 FPS</option>
              <option value={2}>2 FPS</option>
              <option value={5}>5 FPS</option>
              <option value={10}>10 FPS</option>
            </select>
          }
          label="Detection Rate:"
          labelPlacement="start"
        />
      </Box>

      {/* Status Info */}
      {detectionResults && (
        <Paper sx={{ mt: 2, p: 2 }}>
          <Typography variant="body2">
            <strong>Status:</strong> {detectionResults.status} <br />
            <strong>Faces Detected:</strong> {detectionResults.total_faces || 0} <br />
            {detectionResults.faces && detectionResults.faces.length > 0 && (
              <>
                <strong>Primary Emotion:</strong>{' '}
                {ApiService.getEmotionEmoji(detectionResults.faces[0].emotion)}{' '}
                {ApiService.formatEmotionName(detectionResults.faces[0].emotion)}{' '}
                ({(detectionResults.faces[0].confidence * 100).toFixed(1)}%)
              </>
            )}
          </Typography>
        </Paper>
      )}
    </Box>
  );
};

export default WebcamDetection;
