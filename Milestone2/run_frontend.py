#!/usr/bin/env python3
"""
Quick start script for the frontend development server
"""

import os
import sys
import subprocess
from pathlib import Path

def main():
    """Start the frontend development server"""
    print("🚀 Starting React Frontend Development Server...")
    
    # Change to frontend directory
    frontend_dir = Path("frontend")
    
    if not frontend_dir.exists():
        print("❌ Frontend directory not found. Please run setup.py first.")
        sys.exit(1)
    
    # Check if node_modules exists
    node_modules = frontend_dir / "node_modules"
    if not node_modules.exists():
        print("❌ Node modules not found. Please run setup.py first.")
        sys.exit(1)
    
    # Check if package.json exists
    package_json = frontend_dir / "package.json"
    if not package_json.exists():
        print("❌ package.json not found.")
        sys.exit(1)
    
    print("🔧 Starting React development server...")
    print("🌐 Frontend will be available at: http://localhost:3000")
    print("🔄 Auto-reload enabled for development")
    print("🎯 Make sure backend is running on port 8000")
    print("\n" + "="*50)
    
    try:
        # Start the development server
        subprocess.run([
            "npm", "start"
        ], cwd=frontend_dir)
    except KeyboardInterrupt:
        print("\n🛑 Development server stopped by user")
    except Exception as e:
        print(f"❌ Error starting development server: {e}")
        print("💡 Try running: npm start in the frontend directory")

if __name__ == "__main__":
    main()
