#!/usr/bin/env python3
"""
Quick start script for the backend server
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Start the backend server"""
    print("🚀 Starting Emotion Detection Backend Server...")
    
    # Change to backend directory
    backend_dir = Path("backend")
    
    if not backend_dir.exists():
        print("❌ Backend directory not found. Please run setup.py first.")
        sys.exit(1)
    
    # Check if virtual environment exists
    if os.name == 'nt':  # Windows
        python_path = backend_dir / "venv" / "Scripts" / "python.exe"
        activate_cmd = "venv\\Scripts\\activate"
    else:  # Unix/Linux/macOS
        python_path = backend_dir / "venv" / "bin" / "python"
        activate_cmd = "source venv/bin/activate"
    
    if not python_path.exists():
        print("❌ Virtual environment not found. Please run setup.py first.")
        sys.exit(1)
    
    # Check if .env file exists
    env_file = backend_dir / ".env"
    if not env_file.exists():
        print("⚠️  .env file not found. Creating default...")
        with open(env_file, 'w') as f:
            f.write("# Add your Spotify credentials here\n")
            f.write("SPOTIFY_CLIENT_ID=\n")
            f.write("SPOTIFY_CLIENT_SECRET=\n")
        print("📄 Please update backend/.env with your Spotify credentials")
    
    print("🔧 Starting server with uvicorn...")
    print("📡 Backend will be available at: http://localhost:8000")
    print("📖 API docs will be available at: http://localhost:8000/docs")
    print("❤️  Health check: http://localhost:8000/health")
    print("\n" + "="*50)
    
    try:
        # Start the server
        subprocess.run([
            str(python_path),
            "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ], cwd=backend_dir)
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        print("💡 Try running: python backend/main.py")

if __name__ == "__main__":
    main()
