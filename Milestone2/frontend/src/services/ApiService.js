import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class ApiService {
  constructor() {
    this.api = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add request interceptor for logging
    this.api.interceptors.request.use(
      (config) => {
        console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('API Request Error:', error);
        return Promise.reject(error);
      }
    );

    // Add response interceptor for error handling
    this.api.interceptors.response.use(
      (response) => {
        console.log(`API Response: ${response.status} ${response.config.url}`);
        return response;
      },
      (error) => {
        console.error('API Response Error:', error.response?.data || error.message);
        return Promise.reject(error);
      }
    );
  }

  // Health check
  async healthCheck() {
    try {
      const response = await this.api.get('/health');
      return response.data;
    } catch (error) {
      throw new Error(`Health check failed: ${error.message}`);
    }
  }

  // Detect emotion from uploaded file
  async detectEmotionFromFile(file) {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await this.api.post('/detect-emotion', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      return response.data;
    } catch (error) {
      throw new Error(`Emotion detection failed: ${error.response?.data?.detail || error.message}`);
    }
  }

  // Detect emotion from base64 frame (webcam)
  async detectEmotionFromFrame(imageData) {
    try {
      const response = await this.api.post('/detect-emotion-frame', {
        image: imageData
      });

      return response.data;
    } catch (error) {
      throw new Error(`Frame emotion detection failed: ${error.response?.data?.detail || error.message}`);
    }
  }

  // Get Spotify recommendations by emotion
  async getRecommendations(emotion, limit = 10, market = 'US') {
    try {
      const response = await this.api.get(`/recommendations/${emotion}`, {
        params: { limit, market }
      });

      return response.data.tracks || [];
    } catch (error) {
      console.error(`Failed to get recommendations for ${emotion}:`, error);
      // Return empty array instead of throwing to gracefully handle errors
      return [];
    }
  }

  // Get available genres
  async getAvailableGenres() {
    try {
      const response = await this.api.get('/genres');
      return response.data.genres || [];
    } catch (error) {
      console.error('Failed to get genres:', error);
      return [];
    }
  }

  // Get emotion to genre mapping
  async getEmotionMapping() {
    try {
      const response = await this.api.get('/emotion-mapping');
      return response.data.emotion_mapping || {};
    } catch (error) {
      console.error('Failed to get emotion mapping:', error);
      return {};
    }
  }

  // Submit user feedback
  async submitFeedback(emotion, trackId, rating) {
    try {
      const response = await this.api.post('/feedback', {
        emotion,
        track_id: trackId,
        rating
      });

      return response.data;
    } catch (error) {
      throw new Error(`Failed to submit feedback: ${error.response?.data?.detail || error.message}`);
    }
  }

  // Convert canvas to base64 for webcam frames
  canvasToBase64(canvas) {
    return canvas.toDataURL('image/jpeg', 0.8);
  }

  // Convert file to base64
  fileToBase64(file) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.readAsDataURL(file);
      reader.onload = () => resolve(reader.result);
      reader.onerror = error => reject(error);
    });
  }

  // Validate image file
  validateImageFile(file) {
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
    const maxSize = 10 * 1024 * 1024; // 10MB

    if (!validTypes.includes(file.type)) {
      throw new Error('Invalid file type. Please upload a JPEG, PNG, GIF, or WebP image.');
    }

    if (file.size > maxSize) {
      throw new Error('File too large. Please upload an image smaller than 10MB.');
    }

    return true;
  }

  // Format emotion name for display
  formatEmotionName(emotion) {
    if (!emotion) return '';
    return emotion.charAt(0).toUpperCase() + emotion.slice(1).toLowerCase();
  }

  // Get emotion color for UI
  getEmotionColor(emotion) {
    const colors = {
      happy: '#FFD700',
      sad: '#4A90E2',
      angry: '#FF6B6B',
      fear: '#9B59B6',
      surprise: '#F39C12',
      disgust: '#27AE60',
      neutral: '#95A5A6'
    };

    return colors[emotion?.toLowerCase()] || colors.neutral;
  }

  // Get emotion emoji
  getEmotionEmoji(emotion) {
    const emojis = {
      happy: '😊',
      sad: '😢',
      angry: '😠',
      fear: '😨',
      surprise: '😲',
      disgust: '🤢',
      neutral: '😐'
    };

    return emojis[emotion?.toLowerCase()] || emojis.neutral;
  }

  // Retry mechanism for API calls
  async retryRequest(requestFn, maxRetries = 3, delay = 1000) {
    let lastError;

    for (let i = 0; i < maxRetries; i++) {
      try {
        return await requestFn();
      } catch (error) {
        lastError = error;
        if (i < maxRetries - 1) {
          await new Promise(resolve => setTimeout(resolve, delay * (i + 1)));
        }
      }
    }

    throw lastError;
  }
}

const apiServiceInstance = new ApiService();
export default apiServiceInstance;
