import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import os
from typing import Dict, List, Optional
import logging
from dotenv import load_dotenv
import random

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class SpotifyClient:
    """Spotify Web API client for music recommendations based on emotions"""
    
    def __init__(self):
        self.client_id = os.getenv('SPOTIFY_CLIENT_ID')
        self.client_secret = os.getenv('SPOTIFY_CLIENT_SECRET')
        self.spotify = None
        
        # Emotion to genre/mood mapping
        self.emotion_genre_mapping = {
            'happy': {
                'genres': ['pop', 'dance', 'funk', 'disco', 'electronic'],
                'audio_features': {
                    'min_valence': 0.6,
                    'min_energy': 0.6,
                    'min_danceability': 0.5,
                    'target_tempo': 120
                }
            },
            'sad': {
                'genres': ['acoustic', 'indie', 'folk', 'alternative', 'ambient'],
                'audio_features': {
                    'max_valence': 0.4,
                    'max_energy': 0.5,
                    'min_acousticness': 0.3,
                    'target_tempo': 80
                }
            },
            'angry': {
                'genres': ['rock', 'metal', 'punk', 'hard-rock', 'hardcore'],
                'audio_features': {
                    'min_energy': 0.7,
                    'min_loudness': -10,
                    'target_tempo': 140
                }
            },
            'fear': {
                'genres': ['ambient', 'classical', 'new-age', 'meditation'],
                'audio_features': {
                    'max_valence': 0.3,
                    'max_energy': 0.4,
                    'min_instrumentalness': 0.5,
                    'target_tempo': 60
                }
            },
            'surprise': {
                'genres': ['electronic', 'experimental', 'edm', 'techno'],
                'audio_features': {
                    'min_energy': 0.6,
                    'min_danceability': 0.6,
                    'target_tempo': 128
                }
            },
            'disgust': {
                'genres': ['indie', 'alternative', 'grunge', 'post-rock'],
                'audio_features': {
                    'max_valence': 0.4,
                    'target_tempo': 100
                }
            },
            'neutral': {
                'genres': ['pop', 'indie', 'alternative', 'chill'],
                'audio_features': {
                    'target_valence': 0.5,
                    'target_energy': 0.5,
                    'target_tempo': 110
                }
            }
        }
    
    async def initialize(self):
        """Initialize Spotify client with credentials"""
        try:
            if not self.client_id or not self.client_secret:
                logger.warning("Spotify credentials not found. Using mock recommendations.")
                self.spotify = None
                return
            
            # Set up client credentials flow
            client_credentials_manager = SpotifyClientCredentials(
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            
            self.spotify = spotipy.Spotify(
                client_credentials_manager=client_credentials_manager
            )
            
            # Test the connection
            genres = self.spotify.recommendation_genre_seeds()
            logger.info(f"Spotify client initialized successfully. Available genres: {len(genres['genres'])}")
            
        except Exception as e:
            logger.error(f"Error initializing Spotify client: {e}")
            self.spotify = None
    
    def is_authenticated(self) -> bool:
        """Check if Spotify client is authenticated"""
        return self.spotify is not None
    
    def get_emotion_genre_mapping(self) -> Dict:
        """Get the emotion to genre mapping"""
        return self.emotion_genre_mapping
    
    async def get_available_genres(self) -> List[str]:
        """Get available Spotify genres"""
        try:
            if not self.spotify:
                return list(set([
                    genre for emotion_data in self.emotion_genre_mapping.values()
                    for genre in emotion_data['genres']
                ]))
            
            result = self.spotify.recommendation_genre_seeds()
            return result['genres']
            
        except Exception as e:
            logger.error(f"Error getting genres: {e}")
            return []
    
    async def get_recommendations_by_emotion(
        self,
        emotion: str,
        limit: int = 10,
        market: str = "US"
    ) -> List[Dict]:
        """
        Get track recommendations based on detected emotion

        Args:
            emotion: Detected emotion
            limit: Number of tracks to return
            market: Spotify market code

        Returns:
            List of recommended tracks
        """
        try:
            if not self.spotify:
                return self._get_mock_recommendations(emotion, limit)

            # Get emotion mapping
            emotion_data = self.emotion_genre_mapping.get(emotion.lower())
            if not emotion_data:
                emotion_data = self.emotion_genre_mapping['neutral']

            # Select random genres from emotion mapping (ensure variety)
            genres = emotion_data['genres']
            selected_genres = random.sample(genres, min(3, len(genres)))

            # Get audio features for recommendations
            audio_features = emotion_data['audio_features']

            # Add some randomness to prevent identical results
            # Vary the target values slightly each time
            varied_features = audio_features.copy()
            if 'target_valence' in varied_features:
                varied_features['target_valence'] = min(1.0, max(0.0, varied_features['target_valence'] + random.uniform(-0.1, 0.1)))
            if 'target_energy' in varied_features:
                varied_features['target_energy'] = min(1.0, max(0.0, varied_features['target_energy'] + random.uniform(-0.1, 0.1)))
            if 'target_tempo' in varied_features:
                varied_features['target_tempo'] = max(60, min(200, varied_features['target_tempo'] + random.randint(-10, 10)))

            # Get recommendations from Spotify
            recommendations = self.spotify.recommendations(
                seed_genres=selected_genres,
                limit=limit,
                market=market,
                **varied_features
            )

            # Format track information
            tracks = []
            for track in recommendations['tracks']:
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'preview_url': track['preview_url'],
                    'external_url': track['external_urls']['spotify'],
                    'duration_ms': track['duration_ms'],
                    'popularity': track['popularity']
                }

                # Add album art if available
                if track['album']['images']:
                    track_info['album_art'] = track['album']['images'][0]['url']

                tracks.append(track_info)

            logger.info(f"Found {len(tracks)} recommendations for emotion: {emotion}")
            return tracks

        except Exception as e:
            logger.error(f"Error getting recommendations for {emotion}: {e}")
            return self._get_mock_recommendations(emotion, limit)
    
    def _get_mock_recommendations(self, emotion: str, limit: int = 10) -> List[Dict]:
        """
        Get mock recommendations when Spotify API is not available

        Args:
            emotion: Detected emotion
            limit: Number of tracks to return

        Returns:
            List of mock tracks
        """
        mock_tracks = {
            'happy': [
                {'name': 'Happy', 'artist': 'Pharrell Williams', 'album': 'G I R L'},
                {'name': 'Good as Hell', 'artist': 'Lizzo', 'album': 'Cuz I Love You'},
                {'name': 'Can\'t Stop the Feeling!', 'artist': 'Justin Timberlake', 'album': 'Trolls'},
                {'name': 'Walking on Sunshine', 'artist': 'Katrina and the Waves', 'album': 'Walking on Sunshine'},
                {'name': 'Uptown Funk', 'artist': 'Mark Ronson ft. Bruno Mars', 'album': 'Uptown Special'},
                {'name': 'Shake It Off', 'artist': 'Taylor Swift', 'album': '1989'},
                {'name': 'Dancing Queen', 'artist': 'ABBA', 'album': 'Arrival'},
                {'name': 'I Wanna Dance with Somebody', 'artist': 'Whitney Houston', 'album': 'Whitney'},
            ],
            'sad': [
                {'name': 'Someone Like You', 'artist': 'Adele', 'album': '21'},
                {'name': 'Hurt', 'artist': 'Johnny Cash', 'album': 'American IV: The Man Comes Around'},
                {'name': 'Mad World', 'artist': 'Gary Jules', 'album': 'Donnie Darko Soundtrack'},
                {'name': 'Black', 'artist': 'Pearl Jam', 'album': 'Ten'},
                {'name': 'Tears in Heaven', 'artist': 'Eric Clapton', 'album': 'Unplugged'},
                {'name': 'Yesterday', 'artist': 'The Beatles', 'album': 'Help!'},
                {'name': 'Nothing Compares 2 U', 'artist': 'Sinéad O\'Connor', 'album': 'I Do Not Want What I Haven\'t Got'},
            ],
            'angry': [
                {'name': 'Break Stuff', 'artist': 'Limp Bizkit', 'album': 'Significant Other'},
                {'name': 'Killing in the Name', 'artist': 'Rage Against the Machine', 'album': 'Rage Against the Machine'},
                {'name': 'Chop Suey!', 'artist': 'System of a Down', 'album': 'Toxicity'},
                {'name': 'Bodies', 'artist': 'Drowning Pool', 'album': 'Sinner'},
                {'name': 'Freak on a Leash', 'artist': 'Korn', 'album': 'Follow the Leader'},
                {'name': 'Smells Like Teen Spirit', 'artist': 'Nirvana', 'album': 'Nevermind'},
                {'name': 'Welcome to the Jungle', 'artist': 'Guns N\' Roses', 'album': 'Appetite for Destruction'},
            ],
            'fear': [
                {'name': 'Clair de Lune', 'artist': 'Claude Debussy', 'album': 'Suite Bergamasque'},
                {'name': 'Gymnopédie No. 1', 'artist': 'Erik Satie', 'album': 'Gymnopédies'},
                {'name': 'Weightless', 'artist': 'Marconi Union', 'album': 'Weightless'},
                {'name': 'Aqueous Transmission', 'artist': 'Incubus', 'album': 'Morning View'},
                {'name': 'Svefn-g-englar', 'artist': 'Sigur Rós', 'album': 'Ágætis byrjun'},
                {'name': 'The Night', 'artist': 'Max Richter', 'album': 'Sleep'},
            ],
            'surprise': [
                {'name': 'Windowlicker', 'artist': 'Aphex Twin', 'album': 'Windowlicker'},
                {'name': 'Harder Better Faster Stronger', 'artist': 'Daft Punk', 'album': 'Discovery'},
                {'name': 'Strobe', 'artist': 'Deadmau5', 'album': 'For Lack of a Better Name'},
                {'name': 'Satisfaction', 'artist': 'Benny Benassi', 'album': 'Hypnotica'},
                {'name': 'Sandstorm', 'artist': 'Darude', 'album': 'Before the Storm'},
                {'name': 'Levels', 'artist': 'Avicii', 'album': 'Levels'},
            ],
            'disgust': [
                {'name': 'Smells Like Teen Spirit', 'artist': 'Nirvana', 'album': 'Nevermind'},
                {'name': 'Come as You Are', 'artist': 'Nirvana', 'album': 'Nevermind'},
                {'name': 'Lithium', 'artist': 'Nirvana', 'album': 'Nevermind'},
                {'name': 'Heart-Shaped Box', 'artist': 'Nirvana', 'album': 'In Utero'},
            ],
            'neutral': [
                {'name': 'Billie Jean', 'artist': 'Michael Jackson', 'album': 'Thriller'},
                {'name': 'Stairway to Heaven', 'artist': 'Led Zeppelin', 'album': 'Led Zeppelin IV'},
                {'name': 'Bohemian Rhapsody', 'artist': 'Queen', 'album': 'A Night at the Opera'},
                {'name': 'Hotel California', 'artist': 'Eagles', 'album': 'Hotel California'},
            ]
        }

        # Get tracks for emotion, fallback to neutral if not found
        emotion_tracks = mock_tracks.get(emotion.lower(), mock_tracks.get('neutral', []))

        # Shuffle tracks to provide variety
        shuffled_tracks = emotion_tracks.copy()
        random.shuffle(shuffled_tracks)

        # Create mock track objects
        tracks = []
        for i, track in enumerate(shuffled_tracks[:limit]):
            track_info = {
                'id': f'mock_{emotion}_{i}_{random.randint(1000, 9999)}',  # Add random ID for uniqueness
                'name': track['name'],
                'artist': track['artist'],
                'album': track['album'],
                'preview_url': None,
                'external_url': f'https://open.spotify.com/track/mock_{emotion}_{i}',
                'duration_ms': 180000 + random.randint(-30000, 60000),
                'popularity': random.randint(40, 100),
                'album_art': 'https://via.placeholder.com/640x640/1DB954/FFFFFF?text=Mock+Album'
            }
            tracks.append(track_info)

        logger.info(f"Generated {len(tracks)} mock recommendations for emotion: {emotion}")
        return tracks
    
    async def get_track_audio_features(self, track_id: str) -> Optional[Dict]:
        """Get audio features for a specific track"""
        try:
            if not self.spotify:
                return None
            
            features = self.spotify.audio_features(track_id)
            return features[0] if features and features[0] else None
            
        except Exception as e:
            logger.error(f"Error getting audio features for track {track_id}: {e}")
            return None
    
    async def search_tracks(self, query: str, limit: int = 10) -> List[Dict]:
        """Search for tracks by query"""
        try:
            if not self.spotify:
                return []
            
            results = self.spotify.search(q=query, type='track', limit=limit)
            
            tracks = []
            for track in results['tracks']['items']:
                track_info = {
                    'id': track['id'],
                    'name': track['name'],
                    'artist': ', '.join([artist['name'] for artist in track['artists']]),
                    'album': track['album']['name'],
                    'preview_url': track['preview_url'],
                    'external_url': track['external_urls']['spotify'],
                    'duration_ms': track['duration_ms'],
                    'popularity': track['popularity']
                }
                
                if track['album']['images']:
                    track_info['album_art'] = track['album']['images'][0]['url']
                
                tracks.append(track_info)
            
            return tracks
            
        except Exception as e:
            logger.error(f"Error searching tracks: {e}")
            return []

# Example usage
if __name__ == "__main__":
    import asyncio
    
    async def test_spotify_client():
        client = SpotifyClient()
        await client.initialize()
        
        # Test recommendations
        for emotion in ['happy', 'sad', 'angry']:
            recommendations = await client.get_recommendations_by_emotion(emotion, limit=5)
            print(f"\n{emotion.upper()} recommendations:")
            for track in recommendations:
                print(f"  - {track['name']} by {track['artist']}")
    
    asyncio.run(test_spotify_client())
