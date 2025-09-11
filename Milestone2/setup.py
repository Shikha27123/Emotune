#!/usr/bin/env python3
"""
Setup script for Emotion Detection & Spotify Integration project
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, cwd=None):
    """Run a shell command and return result"""
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            cwd=cwd, 
            capture_output=True, 
            text=True,
            check=True
        )
        print(f"✅ {command}")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ {command}")
        print(f"Error: {e.stderr}")
        return None

def setup_backend():
    """Setup Python backend environment"""
    print("\n🔧 Setting up backend...")
    
    backend_dir = Path("backend")
    
    # Create virtual environment
    print("Creating Python virtual environment...")
    run_command("python -m venv venv", cwd=backend_dir)
    
    # Activate virtual environment and install dependencies
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    print("Installing Python dependencies...")
    run_command(f"{pip_cmd} install --upgrade pip", cwd=backend_dir)
    run_command(f"{pip_cmd} install -r requirements.txt", cwd=backend_dir)
    
    # Create necessary directories
    os.makedirs(backend_dir / "models" / "saved_models", exist_ok=True)
    
    print("✅ Backend setup complete!")

def setup_frontend():
    """Setup React frontend environment"""
    print("\n🔧 Setting up frontend...")
    
    frontend_dir = Path("frontend")
    
    # Install Node.js dependencies
    print("Installing Node.js dependencies...")
    run_command("npm install", cwd=frontend_dir)
    
    print("✅ Frontend setup complete!")

def setup_model():
    """Setup model training environment"""
    print("\n🔧 Setting up model training...")
    
    model_dir = Path("model")
    
    # Create necessary directories
    os.makedirs(model_dir / "data", exist_ok=True)
    os.makedirs(model_dir / "saved_models", exist_ok=True)
    
    print("✅ Model setup complete!")

def create_env_file():
    """Create environment file for backend"""
    env_path = Path("backend") / ".env"
    
    if not env_path.exists():
        print("\n📝 Creating environment file...")
        
        with open(env_path, 'w') as f:
            f.write("# Spotify API Credentials\n")
            f.write("SPOTIFY_CLIENT_ID=your_spotify_client_id_here\n")
            f.write("SPOTIFY_CLIENT_SECRET=your_spotify_client_secret_here\n")
            f.write("\n# Optional: Database settings\n")
            f.write("DATABASE_URL=sqlite:///./emotion_detection.db\n")
        
        print("📄 .env file created. Please update with your Spotify credentials.")
        print("🔑 Get Spotify credentials at: https://developer.spotify.com/dashboard")
    else:
        print("✅ .env file already exists")

def show_instructions():
    """Show final setup instructions"""
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    
    print("\n📋 Next Steps:")
    print("1. Update backend/.env with your Spotify API credentials")
    print("   - Visit: https://developer.spotify.com/dashboard")
    print("   - Create an app and get Client ID & Secret")
    
    print("\n2. Train the emotion detection model (optional):")
    print("   cd model")
    print("   python train_model.py")
    
    print("\n3. Start the backend server:")
    if os.name == 'nt':  # Windows
        print("   cd backend")
        print("   venv\\Scripts\\activate")
        print("   python main.py")
    else:  # Unix/Linux/macOS
        print("   cd backend")
        print("   source venv/bin/activate")
        print("   python main.py")
    
    print("\n4. Start the frontend (in another terminal):")
    print("   cd frontend")
    print("   npm start")
    
    print("\n5. Open your browser to: http://localhost:3000")
    
    print("\n📚 Documentation:")
    print("   - Backend API: http://localhost:8000/docs")
    print("   - Health Check: http://localhost:8000/health")
    
    print("\n🎵 Features:")
    print("   - Real-time webcam emotion detection")
    print("   - Image upload emotion analysis")
    print("   - Spotify music recommendations")
    print("   - Modern React UI with Material-UI")

def main():
    """Main setup function"""
    print("🚀 Emotion Detection & Spotify Integration Setup")
    print("="*50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    # Check if npm is available
    try:
        subprocess.run(["npm", "--version"], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Node.js and npm are required")
        print("   Install from: https://nodejs.org/")
        sys.exit(1)
    
    # Run setup steps
    setup_backend()
    setup_frontend()
    setup_model()
    create_env_file()
    show_instructions()

if __name__ == "__main__":
    main()
