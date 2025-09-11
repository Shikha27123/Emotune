import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import {
  Box,
  Typography,
  Button,
  CircularProgress,
  Alert,
  Paper,
  Card,
  CardMedia,
  CardContent,
  Chip
} from '@mui/material';
import {
  CloudUpload,
  Image as ImageIcon,
  Delete,
  Refresh
} from '@mui/icons-material';
import { motion } from 'framer-motion';
import { toast } from 'react-toastify';

import ApiService from '../services/ApiService';

const ImageUpload = ({ onEmotionDetected }) => {
  const [uploadedFile, setUploadedFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [results, setResults] = useState(null);
  const [error, setError] = useState(null);

  // Handle file drop
  const onDrop = useCallback(async (acceptedFiles) => {
    const file = acceptedFiles[0];
    
    if (!file) return;

    try {
      // Validate file
      ApiService.validateImageFile(file);
      
      // Set file and create preview
      setUploadedFile(file);
      setError(null);
      
      const previewUrl = URL.createObjectURL(file);
      setPreview(previewUrl);
      
      // Auto-analyze
      await analyzeImage(file);
      
    } catch (error) {
      setError(error.message);
      toast.error(error.message);
    }
  }, []);

  // Analyze uploaded image
  const analyzeImage = async (file = uploadedFile) => {
    if (!file) {
      setError('No file selected');
      return;
    }

    try {
      setIsAnalyzing(true);
      setError(null);
      
      const result = await ApiService.detectEmotionFromFile(file);
      
      setResults(result);
      
      // Notify parent component
      if (onEmotionDetected) {
        onEmotionDetected(result);
      }

      if (result.faces && result.faces.length > 0) {
        toast.success(`Detected ${result.total_faces} face(s) with emotions!`);
      } else {
        toast.warning('No faces detected in the image');
      }
      
    } catch (error) {
      setError(error.message);
      toast.error(error.message);
    } finally {
      setIsAnalyzing(false);
    }
  };

  // Clear uploaded image
  const clearImage = () => {
    setUploadedFile(null);
    if (preview) {
      URL.revokeObjectURL(preview);
    }
    setPreview(null);
    setResults(null);
    setError(null);
    
    // Notify parent component
    if (onEmotionDetected) {
      onEmotionDetected(null);
    }
  };

  // Dropzone configuration
  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.gif', '.webp']
    },
    multiple: false,
    maxSize: 10 * 1024 * 1024 // 10MB
  });

  return (
    <Box sx={{ width: '100%', height: '100%' }}>
      {!uploadedFile ? (
        // Upload Area
        <motion.div
          initial={{ opacity: 0, scale: 0.9 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.3 }}
        >
          <Paper
            {...getRootProps()}
            sx={{
              height: 400,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              border: '2px dashed',
              borderColor: isDragActive ? 'primary.main' : 'grey.400',
              backgroundColor: isDragActive ? 'action.hover' : 'background.paper',
              cursor: 'pointer',
              transition: 'all 0.3s ease',
              '&:hover': {
                borderColor: 'primary.main',
                backgroundColor: 'action.hover'
              }
            }}
          >
            <input {...getInputProps()} />
            
            <CloudUpload 
              sx={{ 
                fontSize: 64, 
                color: isDragActive ? 'primary.main' : 'grey.500',
                mb: 2 
              }} 
            />
            
            <Typography 
              variant="h6" 
              sx={{ 
                mb: 1, 
                color: isDragActive ? 'primary.main' : 'text.primary' 
              }}
            >
              {isDragActive ? 'Drop image here' : 'Upload Image for Emotion Detection'}
            </Typography>
            
            <Typography variant="body2" color="text.secondary" align="center">
              Drag and drop an image here, or click to select<br />
              Supports: JPEG, PNG, GIF, WebP (max 10MB)
            </Typography>
            
            <Button
              variant="contained"
              startIcon={<ImageIcon />}
              sx={{ mt: 2 }}
            >
              Select Image
            </Button>
          </Paper>
        </motion.div>
      ) : (
        // Preview and Results
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.3 }}
        >
          <Card sx={{ maxHeight: 400, overflow: 'auto' }}>
            {/* Image Preview */}
            <CardMedia
              component="img"
              height="200"
              image={preview}
              alt="Uploaded image"
              sx={{ objectFit: 'contain', backgroundColor: 'black' }}
            />
            
            {/* Results */}
            <CardContent>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
                <Typography variant="h6">
                  Analysis Results
                </Typography>
                
                <Box sx={{ display: 'flex', gap: 1 }}>
                  <Button
                    size="small"
                    onClick={() => analyzeImage()}
                    disabled={isAnalyzing}
                    startIcon={isAnalyzing ? <CircularProgress size={16} /> : <Refresh />}
                  >
                    Re-analyze
                  </Button>
                  
                  <Button
                    size="small"
                    color="error"
                    onClick={clearImage}
                    startIcon={<Delete />}
                  >
                    Clear
                  </Button>
                </Box>
              </Box>

              {/* Loading State */}
              {isAnalyzing && (
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', py: 2 }}>
                  <CircularProgress size={24} sx={{ mr: 2 }} />
                  <Typography>Analyzing emotions...</Typography>
                </Box>
              )}

              {/* Error State */}
              {error && (
                <Alert severity="error" sx={{ mb: 2 }}>
                  {error}
                </Alert>
              )}

              {/* Results Display */}
              {results && !isAnalyzing && (
                <Box>
                  <Typography variant="body2" sx={{ mb: 2 }}>
                    <strong>Status:</strong> {results.status}<br />
                    <strong>Faces Detected:</strong> {results.total_faces || 0}
                  </Typography>

                  {results.faces && results.faces.length > 0 && (
                    <Box>
                      <Typography variant="subtitle2" sx={{ mb: 1 }}>
                        Detected Emotions:
                      </Typography>
                      
                      {results.faces.map((face, index) => (
                        <Box key={index} sx={{ mb: 2, p: 2, backgroundColor: 'action.hover', borderRadius: 1 }}>
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                            <Typography variant="body2">
                              <strong>Face {face.face_id}:</strong>
                            </Typography>
                            
                            <Chip
                              label={`${ApiService.getEmotionEmoji(face.emotion)} ${ApiService.formatEmotionName(face.emotion)}`}
                              size="small"
                              sx={{
                                backgroundColor: ApiService.getEmotionColor(face.emotion),
                                color: 'white',
                                fontWeight: 'bold'
                              }}
                            />
                            
                            <Chip
                              label={`${(face.confidence * 100).toFixed(1)}%`}
                              size="small"
                              variant="outlined"
                            />
                          </Box>
                          
                          <Typography variant="caption" color="text.secondary">
                            Bounding Box: ({face.bounding_box.x}, {face.bounding_box.y}) 
                            {face.bounding_box.width}×{face.bounding_box.height}
                          </Typography>
                        </Box>
                      ))}
                    </Box>
                  )}

                  {results.status === 'no_face_detected' && (
                    <Alert severity="warning">
                      No faces were detected in this image. Try uploading an image with clear, visible faces.
                    </Alert>
                  )}
                </Box>
              )}
            </CardContent>
          </Card>
        </motion.div>
      )}

      {/* Upload Instructions */}
      {!uploadedFile && (
        <Box sx={{ mt: 2 }}>
          <Typography variant="body2" color="text.secondary" align="center">
            <strong>Tips for better results:</strong><br />
            • Use clear, well-lit images<br />
            • Ensure faces are clearly visible<br />
            • Avoid heavily filtered or distorted images
          </Typography>
        </Box>
      )}
    </Box>
  );
};

export default ImageUpload;
