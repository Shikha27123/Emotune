import React, { useState, useRef, useEffect } from 'react';
import {
  Box,
  Typography,
  Paper,
  Card,
  CardMedia,
  CardContent,
  IconButton,
  Button,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  Avatar,
  Slider,
  Chip,
  CircularProgress,
  Alert
} from '@mui/material';
import {
  PlayArrow,
  Pause,
  SkipNext,
  SkipPrevious,
  VolumeUp,
  VolumeOff,
  Shuffle,
  Repeat,
  OpenInNew,
  MusicNote
} from '@mui/icons-material';
import { motion, AnimatePresence } from 'framer-motion';
import { toast } from 'react-toastify';
import ApiService from '../services/ApiService';

const MusicPlayer = ({ currentTrack, recommendations, onTrackSelect, emotion, isLoading }) => {
  const audioRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(0.7);
  const [isMuted, setIsMuted] = useState(false);
  const [currentTrackIndex, setCurrentTrackIndex] = useState(0);
  const [isShuffleMode, setIsShuffleMode] = useState(false);
  const [isRepeatMode, setIsRepeatMode] = useState(false);
  const [audioError, setAudioError] = useState(null);

  // Update current track index when track changes
  useEffect(() => {
    if (currentTrack && recommendations.length > 0) {
      const index = recommendations.findIndex(track => track.id === currentTrack.id);
      if (index !== -1) {
        setCurrentTrackIndex(index);
      }
    }
  }, [currentTrack, recommendations]);

  // Setup audio event listeners
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio) return;

    const updateTime = () => setCurrentTime(audio.currentTime);
    const updateDuration = () => setDuration(audio.duration);
    const handleEnded = () => {
      setIsPlaying(false);
      handleNextTrack();
    };
    const handleError = () => {
      setAudioError('Unable to play this track');
      setIsPlaying(false);
      toast.error('Error playing track');
    };
    const handleCanPlay = () => {
      setAudioError(null);
    };

    audio.addEventListener('timeupdate', updateTime);
    audio.addEventListener('loadedmetadata', updateDuration);
    audio.addEventListener('ended', handleEnded);
    audio.addEventListener('error', handleError);
    audio.addEventListener('canplay', handleCanPlay);

    return () => {
      audio.removeEventListener('timeupdate', updateTime);
      audio.removeEventListener('loadedmetadata', updateDuration);
      audio.removeEventListener('ended', handleEnded);
      audio.removeEventListener('error', handleError);
      audio.removeEventListener('canplay', handleCanPlay);
    };
  }, [currentTrack]);

  // Update audio source when track changes
  useEffect(() => {
    const audio = audioRef.current;
    if (!audio || !currentTrack?.preview_url) return;

    audio.src = currentTrack.preview_url;
    audio.volume = isMuted ? 0 : volume;
    setCurrentTime(0);
    setAudioError(null);
    
    if (isPlaying) {
      audio.play().catch(() => {
        setIsPlaying(false);
        setAudioError('Unable to play this track');
      });
    }
  }, [currentTrack]);

  // Update volume
  useEffect(() => {
    const audio = audioRef.current;
    if (audio) {
      audio.volume = isMuted ? 0 : volume;
    }
  }, [volume, isMuted]);

  // Play/Pause functionality
  const togglePlayPause = async () => {
    if (!currentTrack?.preview_url) {
      toast.warning('No preview available for this track');
      return;
    }

    const audio = audioRef.current;
    
    try {
      if (isPlaying) {
        audio.pause();
        setIsPlaying(false);
      } else {
        await audio.play();
        setIsPlaying(true);
      }
    } catch (error) {
      setIsPlaying(false);
      setAudioError('Unable to play this track');
      toast.error('Error playing track');
    }
  };

  // Next track
  const handleNextTrack = () => {
    if (recommendations.length === 0) return;

    let nextIndex;
    if (isShuffleMode) {
      nextIndex = Math.floor(Math.random() * recommendations.length);
    } else {
      nextIndex = (currentTrackIndex + 1) % recommendations.length;
    }

    const nextTrack = recommendations[nextIndex];
    onTrackSelect(nextTrack);
    setCurrentTrackIndex(nextIndex);
  };

  // Previous track
  const handlePreviousTrack = () => {
    if (recommendations.length === 0) return;

    let prevIndex;
    if (isShuffleMode) {
      prevIndex = Math.floor(Math.random() * recommendations.length);
    } else {
      prevIndex = currentTrackIndex === 0 ? recommendations.length - 1 : currentTrackIndex - 1;
    }

    const prevTrack = recommendations[prevIndex];
    onTrackSelect(prevTrack);
    setCurrentTrackIndex(prevIndex);
  };

  // Seek functionality
  const handleSeek = (event, newValue) => {
    const audio = audioRef.current;
    if (audio && duration) {
      audio.currentTime = (newValue / 100) * duration;
      setCurrentTime(audio.currentTime);
    }
  };

  // Volume control
  const handleVolumeChange = (event, newValue) => {
    setVolume(newValue / 100);
  };

  // Toggle mute
  const toggleMute = () => {
    setIsMuted(!isMuted);
  };

  // Toggle shuffle
  const toggleShuffle = () => {
    setIsShuffleMode(!isShuffleMode);
    toast.info(isShuffleMode ? 'Shuffle disabled' : 'Shuffle enabled');
  };

  // Toggle repeat
  const toggleRepeat = () => {
    setIsRepeatMode(!isRepeatMode);
    toast.info(isRepeatMode ? 'Repeat disabled' : 'Repeat enabled');
  };

  // Format time display
  const formatTime = (time) => {
    if (!time || isNaN(time)) return '0:00';
    const minutes = Math.floor(time / 60);
    const seconds = Math.floor(time % 60);
    return `${minutes}:${seconds.toString().padStart(2, '0')}`;
  };

  // Get progress percentage
  const getProgress = () => {
    if (!duration || duration === 0) return 0;
    return (currentTime / duration) * 100;
  };

  return (
    <Paper sx={{ p: 3 }}>
      <audio ref={audioRef} preload="metadata" />
      
      <Typography variant="h5" gutterBottom>
        Music Player
        {emotion && (
          <Chip 
            label={`${ApiService.getEmotionEmoji(emotion)} ${ApiService.formatEmotionName(emotion)} Vibes`}
            sx={{ ml: 2, backgroundColor: ApiService.getEmotionColor(emotion), color: 'white' }}
          />
        )}
      </Typography>

      <Box sx={{ display: 'flex', gap: 3 }}>
        {/* Current Track Display */}
        <Box sx={{ flex: 1 }}>
          <AnimatePresence mode="wait">
            {currentTrack ? (
              <motion.div
                key={currentTrack.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ duration: 0.3 }}
              >
                <Card sx={{ display: 'flex', mb: 2 }}>
                  {/* Album Art */}
                  <CardMedia
                    component="img"
                    sx={{ width: 120, height: 120 }}
                    image={currentTrack.album_art || '/default-album.png'}
                    alt={currentTrack.album}
                  />
                  
                  {/* Track Info */}
                  <Box sx={{ display: 'flex', flexDirection: 'column', flex: 1 }}>
                    <CardContent sx={{ flex: '1 0 auto', pb: 1 }}>
                      <Typography variant="h6" noWrap>
                        {currentTrack.name}
                      </Typography>
                      <Typography variant="subtitle1" color="text.secondary" noWrap>
                        {currentTrack.artist}
                      </Typography>
                      <Typography variant="body2" color="text.secondary" noWrap>
                        {currentTrack.album}
                      </Typography>
                      
                      {/* External Link */}
                      <Button
                        size="small"
                        startIcon={<OpenInNew />}
                        href={currentTrack.external_url}
                        target="_blank"
                        sx={{ mt: 1 }}
                      >
                        Open in Spotify
                      </Button>
                    </CardContent>
                  </Box>
                </Card>

                {/* Audio Error */}
                {audioError && (
                  <Alert severity="warning" sx={{ mb: 2 }}>
                    {audioError}. This track may not have a preview available.
                  </Alert>
                )}

                {/* Player Controls */}
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <IconButton onClick={toggleShuffle} color={isShuffleMode ? 'primary' : 'default'}>
                    <Shuffle />
                  </IconButton>
                  
                  <IconButton onClick={handlePreviousTrack} disabled={recommendations.length === 0}>
                    <SkipPrevious />
                  </IconButton>
                  
                  <IconButton
                    onClick={togglePlayPause}
                    sx={{ 
                      bgcolor: 'primary.main', 
                      color: 'white',
                      mx: 1,
                      '&:hover': { bgcolor: 'primary.dark' }
                    }}
                    size="large"
                    disabled={!currentTrack?.preview_url}
                  >
                    {isPlaying ? <Pause /> : <PlayArrow />}
                  </IconButton>
                  
                  <IconButton onClick={handleNextTrack} disabled={recommendations.length === 0}>
                    <SkipNext />
                  </IconButton>
                  
                  <IconButton onClick={toggleRepeat} color={isRepeatMode ? 'primary' : 'default'}>
                    <Repeat />
                  </IconButton>
                </Box>

                {/* Progress Bar */}
                <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
                  <Typography variant="caption" sx={{ minWidth: 40 }}>
                    {formatTime(currentTime)}
                  </Typography>
                  
                  <Slider
                    value={getProgress()}
                    onChange={handleSeek}
                    sx={{ mx: 2 }}
                    disabled={!currentTrack?.preview_url}
                  />
                  
                  <Typography variant="caption" sx={{ minWidth: 40 }}>
                    {formatTime(duration)}
                  </Typography>
                </Box>

                {/* Volume Control */}
                <Box sx={{ display: 'flex', alignItems: 'center', maxWidth: 200 }}>
                  <IconButton onClick={toggleMute} size="small">
                    {isMuted || volume === 0 ? <VolumeOff /> : <VolumeUp />}
                  </IconButton>
                  
                  <Slider
                    value={isMuted ? 0 : volume * 100}
                    onChange={handleVolumeChange}
                    sx={{ ml: 1 }}
                    size="small"
                  />
                </Box>
              </motion.div>
            ) : (
              <motion.div
                key="no-track"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                <Box sx={{ textAlign: 'center', py: 4 }}>
                  <MusicNote sx={{ fontSize: 64, color: 'grey.400', mb: 2 }} />
                  <Typography variant="h6" color="text.secondary">
                    No Track Selected
                  </Typography>
                  <Typography variant="body2" color="text.secondary">
                    {isLoading ? 'Loading recommendations...' : 'Detect an emotion to get music recommendations'}
                  </Typography>
                </Box>
              </motion.div>
            )}
          </AnimatePresence>
        </Box>

        {/* Recommendations List */}
        <Box sx={{ flex: 1, minWidth: 300 }}>
          <Typography variant="h6" gutterBottom>
            Recommendations
            {isLoading && <CircularProgress size={20} sx={{ ml: 1 }} />}
          </Typography>
          
          {recommendations.length > 0 ? (
            <List sx={{ maxHeight: 400, overflow: 'auto' }}>
              {recommendations.map((track, index) => (
                <motion.div
                  key={track.id}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: index * 0.1 }}
                >
                  <ListItem
                    button
                    onClick={() => onTrackSelect(track)}
                    selected={currentTrack?.id === track.id}
                    sx={{ 
                      borderRadius: 1, 
                      mb: 0.5,
                      '&.Mui-selected': {
                        backgroundColor: 'primary.light',
                        '&:hover': {
                          backgroundColor: 'primary.light',
                        }
                      }
                    }}
                  >
                    <ListItemAvatar>
                      <Avatar src={track.album_art} variant="rounded">
                        <MusicNote />
                      </Avatar>
                    </ListItemAvatar>
                    
                    <ListItemText
                      primary={track.name}
                      secondary={`${track.artist} • ${track.album}`}
                      primaryTypographyProps={{ noWrap: true }}
                      secondaryTypographyProps={{ noWrap: true }}
                    />
                    
                    {currentTrack?.id === track.id && isPlaying && (
                      <motion.div
                        animate={{ scale: [1, 1.2, 1] }}
                        transition={{ repeat: Infinity, duration: 1 }}
                      >
                        <PlayArrow color="primary" />
                      </motion.div>
                    )}
                  </ListItem>
                </motion.div>
              ))}
            </List>
          ) : (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <Typography variant="body2" color="text.secondary">
                {isLoading ? 'Getting recommendations...' : 'No recommendations available'}
              </Typography>
            </Box>
          )}
        </Box>
      </Box>
    </Paper>
  );
};

export default MusicPlayer;
