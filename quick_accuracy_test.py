#!/usr/bin/env python3
"""
Quick Accuracy Test for Emotion Detection Project
"""

import requests
import time
import json

def check_backend_status():
    """Check if backend is running and responding"""
    try:
        print("🔍 Checking backend connection...")
        response = requests.get("http://localhost:8000/health", timeout=5)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Backend is running!")
            print(f"   - API Status: {data.get('api_status', 'unknown')}")
            print(f"   - Model Loaded: {data.get('model_loaded', False)}")
            print(f"   - Spotify Connected: {data.get('spotify_connected', False)}")
            return True
        else:
            print(f"❌ Backend responding with status: {response.status_code}")
            return False
            
    except requests.ConnectionError:
        print("❌ Cannot connect to backend!")
        print("💡 Make sure backend is running: python backend/main.py")
        return False
    except Exception as e:
        print(f"❌ Error checking backend: {e}")
        return False

def test_emotion_endpoints():
    """Test emotion detection endpoints"""
    print("\n🧪 Testing emotion detection endpoints...")
    
    # Test emotion mapping
    try:
        response = requests.get("http://localhost:8000/emotion-mapping", timeout=5)
        if response.status_code == 200:
            mapping = response.json()
            print("✅ Emotion mapping endpoint working")
            emotions = list(mapping.get('emotion_mapping', {}).keys())
            print(f"   - Supported emotions: {', '.join(emotions)}")
        else:
            print("❌ Emotion mapping endpoint failed")
    except Exception as e:
        print(f"❌ Error testing emotion mapping: {e}")
    
    # Test recommendation endpoint
    try:
        response = requests.get("http://localhost:8000/recommendations/happy", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✅ Recommendations endpoint working")
            print(f"   - Sample tracks for 'happy': {len(data.get('tracks', []))} tracks")
        else:
            print("❌ Recommendations endpoint failed")
    except Exception as e:
        print(f"❌ Error testing recommendations: {e}")

def test_performance():
    """Test system performance"""
    print("\n⚡ Testing system performance...")
    
    # Test multiple recommendation requests
    emotions = ['happy', 'sad', 'angry', 'neutral']
    response_times = []
    
    for emotion in emotions:
        try:
            start_time = time.time()
            response = requests.get(f"http://localhost:8000/recommendations/{emotion}", timeout=10)
            end_time = time.time()
            
            if response.status_code == 200:
                response_time = end_time - start_time
                response_times.append(response_time)
                print(f"   ✅ {emotion}: {response_time:.3f}s")
            else:
                print(f"   ❌ {emotion}: Failed")
                
        except Exception as e:
            print(f"   ❌ {emotion}: Error - {e}")
    
    if response_times:
        avg_time = sum(response_times) / len(response_times)
        print(f"\n📊 Performance Summary:")
        print(f"   - Average response time: {avg_time:.3f} seconds")
        print(f"   - Fastest response: {min(response_times):.3f} seconds")
        print(f"   - Slowest response: {max(response_times):.3f} seconds")
        print(f"   - Throughput: {1/avg_time:.1f} requests/second")

def manual_accuracy_guide():
    """Provide guide for manual accuracy testing"""
    print("\n📝 MANUAL ACCURACY TESTING GUIDE")
    print("=" * 50)
    
    print("🎯 Step 1: Test Different Emotions")
    print("   1. Go to your browser: http://localhost:3000")
    print("   2. Try both Webcam and Upload modes")
    print("   3. Test these emotions:")
    
    emotions_to_test = [
        ("😊 Happy", "Smile broadly, show teeth"),
        ("😢 Sad", "Frown, look downward"),
        ("😠 Angry", "Furrow brows, tense face"),
        ("😨 Fear", "Wide eyes, open mouth slightly"),
        ("😲 Surprise", "Raised eyebrows, wide eyes"),
        ("🤢 Disgust", "Wrinkled nose, slight frown"),
        ("😐 Neutral", "Relaxed, no expression")
    ]
    
    for emotion, instruction in emotions_to_test:
        print(f"   • {emotion}: {instruction}")
    
    print("\n📊 Step 2: Record Results")
    print("   • Note the predicted emotion and confidence score")
    print("   • Count correct vs incorrect predictions")
    print("   • Test multiple times for each emotion")
    
    print("\n🎯 Step 3: Calculate Accuracy")
    print("   • Accuracy = (Correct Predictions / Total Predictions) × 100%")
    print("   • Good accuracy: 70%+ for emotion detection")
    print("   • Excellent accuracy: 85%+")
    
    print("\n💡 Step 4: What to Look For")
    print("   ✅ Fast response time (< 2 seconds)")
    print("   ✅ High confidence scores (> 0.7)")
    print("   ✅ Consistent predictions for same emotion")
    print("   ✅ Music recommendations match emotions")
    print("   ✅ No network errors or crashes")

def accuracy_checklist():
    """Provide accuracy evaluation checklist"""
    print("\n📋 EMOTION DETECTION ACCURACY CHECKLIST")
    print("=" * 50)
    
    checklist = [
        "Backend server starts without errors",
        "Model loads successfully", 
        "Face detection works in real-time",
        "Emotions are predicted with reasonable confidence",
        "Predictions change appropriately with expression changes",
        "Music recommendations match detected emotions",
        "System handles multiple faces correctly",
        "No crashes or errors during extended use",
        "Response times are under 2 seconds",
        "Confidence scores are generally above 0.6"
    ]
    
    print("Check each item by testing your system:")
    for i, item in enumerate(checklist, 1):
        print(f"   {i:2d}. [ ] {item}")
    
    print("\n🏆 GRADING SCALE:")
    print("   • 10/10 items: A+ (Production Ready)")
    print("   • 8-9/10 items: A (Excellent)")
    print("   • 6-7/10 items: B (Good)")
    print("   • 4-5/10 items: C (Needs Improvement)")
    print("   • <4/10 items: D (Major Issues)")

def main():
    """Main function"""
    print("🎯 QUICK EMOTION DETECTION ACCURACY TEST")
    print("=" * 60)
    
    # Step 1: Check backend
    if not check_backend_status():
        print("\n❌ Backend not running. Please start it first:")
        print("   cd backend")
        print("   python main.py")
        return
    
    # Step 2: Test endpoints
    test_emotion_endpoints()
    
    # Step 3: Test performance
    test_performance()
    
    # Step 4: Provide manual testing guide
    manual_accuracy_guide()
    
    # Step 5: Provide checklist
    accuracy_checklist()
    
    print(f"\n🎉 QUICK TEST COMPLETE!")
    print("Now follow the manual testing guide to evaluate accuracy!")

if __name__ == "__main__":
    main()
