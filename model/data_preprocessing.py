import pandas as pd
import numpy as np
import cv2
import os
from sklearn.model_selection import train_test_split
from tensorflow.keras.utils import to_categorical
import matplotlib.pyplot as plt

def load_fer2013_dataset(csv_path='data/fer2013.csv'):
    """
    Load and preprocess FER2013 dataset from CSV file
    
    Args:
        csv_path (str): Path to FER2013 CSV file
    
    Returns:
        tuple: (X_train, X_val, X_test, y_train, y_val, y_test)
    """
    try:
        # Load CSV file
        df = pd.read_csv(csv_path)
        print(f"Loaded {len(df)} samples from FER2013 dataset")
        
        # Extract pixels and labels
        pixels = df['pixels'].tolist()
        emotions = df['emotion'].tolist()
        
        # Convert pixel strings to numpy arrays
        X = []
        for pixel_sequence in pixels:
            pixel_array = np.array([int(pixel) for pixel in pixel_sequence.split(' ')])
            # Reshape to 48x48 and normalize
            face = pixel_array.reshape(48, 48) / 255.0
            X.append(face)
        
        X = np.array(X)
        y = np.array(emotions)
        
        # Reshape for CNN input (add channel dimension)
        X = X.reshape(-1, 48, 48, 1)
        
        # Convert labels to categorical
        y = to_categorical(y, num_classes=7)
        
        # Split dataset based on Usage column if available
        if 'Usage' in df.columns:
            train_mask = df['Usage'] == 'Training'
            val_mask = df['Usage'] == 'PublicTest'
            test_mask = df['Usage'] == 'PrivateTest'
            
            X_train = X[train_mask]
            y_train = y[train_mask]
            X_val = X[val_mask]
            y_val = y[val_mask]
            X_test = X[test_mask]
            y_test = y[test_mask]
        else:
            # If no Usage column, split manually
            X_temp, X_test, y_temp, y_test = train_test_split(
                X, y, test_size=0.15, random_state=42, stratify=y
            )
            X_train, X_val, y_train, y_val = train_test_split(
                X_temp, y_temp, test_size=0.176, random_state=42, stratify=y_temp  # 0.15/0.85 ≈ 0.176
            )
        
        print(f"Training set: {X_train.shape[0]} samples")
        print(f"Validation set: {X_val.shape[0]} samples")
        print(f"Test set: {X_test.shape[0]} samples")
        
        return X_train, X_val, X_test, y_train, y_val, y_test
        
    except FileNotFoundError:
        print(f"FER2013 dataset not found at {csv_path}")
        return None, None, None, None, None, None
    except Exception as e:
        print(f"Error loading FER2013 dataset: {e}")
        return None, None, None, None, None, None

def load_folder_dataset(data_dir='data/emotion_images'):
    """
    Load emotion dataset from folder structure
    Expected structure:
    data_dir/
    ├── angry/
    ├── disgust/
    ├── fear/
    ├── happy/
    ├── sad/
    ├── surprise/
    └── neutral/
    
    Args:
        data_dir (str): Path to root directory containing emotion folders
    
    Returns:
        tuple: (X_train, X_val, X_test, y_train, y_val, y_test)
    """
    emotion_labels = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
    
    X = []
    y = []
    
    try:
        for emotion_idx, emotion in enumerate(emotion_labels):
            emotion_dir = os.path.join(data_dir, emotion)
            
            if not os.path.exists(emotion_dir):
                print(f"Warning: {emotion_dir} not found")
                continue
            
            image_files = [f for f in os.listdir(emotion_dir) 
                          if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
            
            print(f"Loading {len(image_files)} images for {emotion}")
            
            for image_file in image_files:
                image_path = os.path.join(emotion_dir, image_file)
                
                # Load and preprocess image
                try:
                    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
                    if image is None:
                        continue
                    
                    # Resize to 48x48
                    image = cv2.resize(image, (48, 48))
                    
                    # Normalize pixel values
                    image = image / 255.0
                    
                    X.append(image)
                    y.append(emotion_idx)
                    
                except Exception as e:
                    print(f"Error loading {image_path}: {e}")
                    continue
        
        if len(X) == 0:
            print("No images loaded from folder dataset")
            return None, None, None, None, None, None
        
        X = np.array(X)
        y = np.array(y)
        
        # Reshape for CNN input
        X = X.reshape(-1, 48, 48, 1)
        
        # Convert labels to categorical
        y = to_categorical(y, num_classes=7)
        
        # Split dataset
        X_temp, X_test, y_temp, y_test = train_test_split(
            X, y, test_size=0.15, random_state=42, stratify=y
        )
        X_train, X_val, y_train, y_val = train_test_split(
            X_temp, y_temp, test_size=0.176, random_state=42, stratify=y_temp
        )
        
        print(f"Total images loaded: {len(X)}")
        print(f"Training set: {X_train.shape[0]} samples")
        print(f"Validation set: {X_val.shape[0]} samples")
        print(f"Test set: {X_test.shape[0]} samples")
        
        return X_train, X_val, X_test, y_train, y_val, y_test
        
    except Exception as e:
        print(f"Error loading folder dataset: {e}")
        return None, None, None, None, None, None

def preprocess_single_image(image_path):
    """
    Preprocess a single image for emotion prediction
    
    Args:
        image_path (str): Path to the image file
    
    Returns:
        np.ndarray: Preprocessed image ready for model prediction
    """
    try:
        # Load image
        image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
        
        if image is None:
            raise ValueError(f"Could not load image from {image_path}")
        
        # Resize to 48x48
        image = cv2.resize(image, (48, 48))
        
        # Normalize pixel values
        image = image / 255.0
        
        # Reshape for model input
        image = image.reshape(1, 48, 48, 1)
        
        return image
        
    except Exception as e:
        print(f"Error preprocessing image {image_path}: {e}")
        return None

def preprocess_face_region(face_array):
    """
    Preprocess detected face region for emotion prediction
    
    Args:
        face_array (np.ndarray): Face region as numpy array
    
    Returns:
        np.ndarray: Preprocessed face ready for model prediction
    """
    try:
        # Convert to grayscale if needed
        if len(face_array.shape) == 3:
            face_array = cv2.cvtColor(face_array, cv2.COLOR_BGR2GRAY)
        
        # Resize to 48x48
        face_array = cv2.resize(face_array, (48, 48))
        
        # Normalize pixel values
        face_array = face_array / 255.0
        
        # Reshape for model input
        face_array = face_array.reshape(1, 48, 48, 1)
        
        return face_array
        
    except Exception as e:
        print(f"Error preprocessing face region: {e}")
        return None

def visualize_data_distribution(y, emotion_labels=None):
    """
    Visualize emotion class distribution
    
    Args:
        y (np.ndarray): One-hot encoded labels
        emotion_labels (list): List of emotion label names
    """
    if emotion_labels is None:
        emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']
    
    # Convert one-hot to class indices
    y_classes = np.argmax(y, axis=1)
    
    # Count samples per class
    unique, counts = np.unique(y_classes, return_counts=True)
    
    plt.figure(figsize=(10, 6))
    plt.bar([emotion_labels[i] for i in unique], counts)
    plt.title('Emotion Class Distribution')
    plt.xlabel('Emotion')
    plt.ylabel('Number of Samples')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()

def load_and_preprocess_data():
    """
    Main function to load and preprocess emotion detection data
    Tries FER2013 CSV first, then folder structure, then creates dummy data
    
    Returns:
        tuple: (X_train, X_val, X_test, y_train, y_val, y_test)
    """
    print("Attempting to load emotion detection dataset...")
    
    # Try FER2013 CSV format first
    data = load_fer2013_dataset('data/fer2013.csv')
    if data[0] is not None:
        print("Successfully loaded FER2013 dataset")
        return data
    
    # Try folder structure
    data = load_folder_dataset('data/emotion_images')
    if data[0] is not None:
        print("Successfully loaded folder-based dataset")
        return data
    
    # If no real data found, create dummy data for testing
    print("No dataset found. Creating dummy data for demonstration...")
    
    # Create dummy data
    np.random.seed(42)
    n_train, n_val, n_test = 1000, 200, 200
    
    X_train = np.random.rand(n_train, 48, 48, 1)
    X_val = np.random.rand(n_val, 48, 48, 1)
    X_test = np.random.rand(n_test, 48, 48, 1)
    
    y_train = to_categorical(np.random.randint(0, 7, n_train), 7)
    y_val = to_categorical(np.random.randint(0, 7, n_val), 7)
    y_test = to_categorical(np.random.randint(0, 7, n_test), 7)
    
    print(f"Created dummy dataset:")
    print(f"Training set: {X_train.shape[0]} samples")
    print(f"Validation set: {X_val.shape[0]} samples")
    print(f"Test set: {X_test.shape[0]} samples")
    
    return X_train, X_val, X_test, y_train, y_val, y_test

if __name__ == "__main__":
    # Test data loading
    X_train, X_val, X_test, y_train, y_val, y_test = load_and_preprocess_data()
    
    if X_train is not None:
        print("Data loading successful!")
        print(f"Training data shape: {X_train.shape}")
        print(f"Training labels shape: {y_train.shape}")
        
        # Visualize data distribution
        visualize_data_distribution(y_train)
    else:
        print("Failed to load data")
