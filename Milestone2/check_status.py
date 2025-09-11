#!/usr/bin/env python3
"""
Quick status checker for the emotion detection system
"""

import requests
import time
import subprocess
import os

def check_port(port, name):
    """Check if a port is responding"""
    try:
        response = requests.get(f"http://localhost:{port}", timeout=5)
        print(f"✅ {name} (port {port}): Running - Status {response.status_code}")
        return True
    except requests.ConnectionError:
        print(f"❌ {name} (port {port}): Not responding")
        return False
    except Exception as e:
        print(f"⚠️  {name} (port {port}): Error - {e}")
        return False

def check_backend_health():
    """Check backend health endpoint"""
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Backend Health: {data.get('api_status', 'unknown')}")
            print(f"   - Model loaded: {data.get('model_loaded', False)}")
            print(f"   - Spotify connected: {data.get('spotify_connected', False)}")
            return True
        else:
            print(f"⚠️  Backend Health: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend Health: {e}")
        return False

def main():
    print("🔍 Emotion Detection System Status Check")
    print("=" * 50)
    
    # Check services
    frontend_ok = check_port(3000, "Frontend (React)")
    backend_ok = check_port(8000, "Backend (FastAPI)")
    
    print("\n📊 Detailed Backend Status:")
    if backend_ok:
        check_backend_health()
    
    print("\n💡 Next Steps:")
    if frontend_ok and backend_ok:
        print("🎉 All systems running! Open http://localhost:3000 in your browser")
    elif frontend_ok:
        print("⚠️  Frontend is running but backend may have issues")
        print("   Try restarting the backend with: python run_backend.py")
    elif backend_ok:
        print("⚠️  Backend is running but frontend may have issues")
        print("   Try restarting the frontend with: npm start (in frontend folder)")
    else:
        print("❌ Both services may need to be restarted")
        print("   Run: python run_backend.py")
        print("   Run: python run_frontend.py")
    
    print("\n🔗 Quick Links:")
    print("   Frontend: http://localhost:3000")
    print("   Backend API: http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("   Health Check: http://localhost:8000/health")

if __name__ == "__main__":
    main()
