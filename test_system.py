#!/usr/bin/env python3
"""
System testing script to validate the complete emotion detection pipeline
"""

import asyncio
import aiohttp
import json
import base64
import io
from PIL import Image, ImageDraw
import numpy as np
import time
from pathlib import Path

class SystemTester:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def test_health_check(self):
        """Test backend health endpoint"""
        print("🔍 Testing health check...")
        
        try:
            async with self.session.get(f"{self.backend_url}/health") as response:
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Health check passed: {data}")
                    return True
                else:
                    print(f"❌ Health check failed: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False
    
    def create_test_image(self, width=640, height=480):
        """Create a test image with a simple face-like pattern"""
        # Create a test image
        img = Image.new('RGB', (width, height), color='lightblue')
        draw = ImageDraw.Draw(img)
        
        # Draw a simple face
        # Head (circle)
        draw.ellipse([width//4, height//4, 3*width//4, 3*height//4], 
                    fill='peachpuff', outline='black', width=2)
        
        # Eyes
        eye_y = height//2 - 30
        draw.ellipse([width//2 - 60, eye_y, width//2 - 30, eye_y + 20], 
                    fill='black')
        draw.ellipse([width//2 + 30, eye_y, width//2 + 60, eye_y + 20], 
                    fill='black')
        
        # Mouth (smile)
        draw.arc([width//2 - 40, height//2 + 10, width//2 + 40, height//2 + 60], 
                start=0, end=180, fill='black', width=3)
        
        return img
    
    def image_to_base64(self, img):
        """Convert PIL image to base64 string"""
        buffered = io.BytesIO()
        img.save(buffered, format="JPEG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/jpeg;base64,{img_str}"
    
    async def test_emotion_detection_frame(self):
        """Test emotion detection from frame (base64)"""
        print("🔍 Testing emotion detection from frame...")
        
        try:
            # Create test image
            test_img = self.create_test_image()
            img_data = self.image_to_base64(test_img)
            
            # Send request
            payload = {"image": img_data}
            async with self.session.post(
                f"{self.backend_url}/detect-emotion-frame",
                json=payload
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Frame detection passed: {data}")
                    return True
                else:
                    text = await response.text()
                    print(f"❌ Frame detection failed: {response.status} - {text}")
                    return False
                    
        except Exception as e:
            print(f"❌ Frame detection error: {e}")
            return False
    
    async def test_emotion_detection_upload(self):
        """Test emotion detection from file upload"""
        print("🔍 Testing emotion detection from file upload...")
        
        try:
            # Create test image
            test_img = self.create_test_image()
            
            # Save to bytes
            img_bytes = io.BytesIO()
            test_img.save(img_bytes, format='JPEG')
            img_bytes.seek(0)
            
            # Send as multipart form data
            data = aiohttp.FormData()
            data.add_field('file', img_bytes, filename='test.jpg', 
                          content_type='image/jpeg')
            
            async with self.session.post(
                f"{self.backend_url}/detect-emotion",
                data=data
            ) as response:
                
                if response.status == 200:
                    data = await response.json()
                    print(f"✅ Upload detection passed: {data}")
                    return True
                else:
                    text = await response.text()
                    print(f"❌ Upload detection failed: {response.status} - {text}")
                    return False
                    
        except Exception as e:
            print(f"❌ Upload detection error: {e}")
            return False
    
    async def test_spotify_recommendations(self):
        """Test Spotify recommendations for all emotions"""
        print("🔍 Testing Spotify recommendations...")
        
        emotions = ['happy', 'sad', 'angry', 'fear', 'surprise', 'disgust', 'neutral']
        results = {}
        
        for emotion in emotions:
            try:
                async with self.session.get(
                    f"{self.backend_url}/recommendations/{emotion}",
                    params={"limit": 5}
                ) as response:
                    
                    if response.status == 200:
                        data = await response.json()
                        results[emotion] = len(data.get('tracks', []))
                        print(f"✅ {emotion}: {results[emotion]} tracks")
                    else:
                        results[emotion] = 0
                        print(f"❌ {emotion}: Failed ({response.status})")
                        
            except Exception as e:
                results[emotion] = 0
                print(f"❌ {emotion}: Error - {e}")
        
        success = sum(1 for count in results.values() if count > 0)
        print(f"📊 Recommendations: {success}/{len(emotions)} emotions working")
        return success > 0
    
    async def test_emotion_mapping(self):
        """Test emotion to genre mapping endpoint"""
        print("🔍 Testing emotion mapping...")
        
        try:
            async with self.session.get(f"{self.backend_url}/emotion-mapping") as response:
                if response.status == 200:
                    data = await response.json()
                    mapping = data.get('emotion_mapping', {})
                    print(f"✅ Emotion mapping: {len(mapping)} emotions mapped")
                    return True
                else:
                    print(f"❌ Emotion mapping failed: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Emotion mapping error: {e}")
            return False
    
    async def test_performance(self):
        """Test system performance with multiple requests"""
        print("🔍 Testing performance...")
        
        # Create test image once
        test_img = self.create_test_image()
        img_data = self.image_to_base64(test_img)
        
        # Test multiple requests
        num_requests = 5
        start_time = time.time()
        
        tasks = []
        for i in range(num_requests):
            task = self.session.post(
                f"{self.backend_url}/detect-emotion-frame",
                json={"image": img_data}
            )
            tasks.append(task)
        
        # Execute all requests concurrently
        responses = await asyncio.gather(*tasks, return_exceptions=True)
        
        end_time = time.time()
        elapsed = end_time - start_time
        
        # Count successful responses
        successful = 0
        for response in responses:
            if isinstance(response, aiohttp.ClientResponse) and response.status == 200:
                successful += 1
                response.close()
        
        avg_time = elapsed / num_requests
        print(f"📊 Performance: {successful}/{num_requests} requests successful")
        print(f"⏱️  Average response time: {avg_time:.3f}s")
        print(f"🚀 Requests per second: {num_requests/elapsed:.1f}")
        
        return successful > 0

async def run_tests():
    """Run all system tests"""
    print("🧪 Starting System Tests")
    print("=" * 50)
    
    async with SystemTester() as tester:
        tests = [
            ("Health Check", tester.test_health_check),
            ("Emotion Detection (Frame)", tester.test_emotion_detection_frame),
            ("Emotion Detection (Upload)", tester.test_emotion_detection_upload),
            ("Spotify Recommendations", tester.test_spotify_recommendations),
            ("Emotion Mapping", tester.test_emotion_mapping),
            ("Performance Test", tester.test_performance),
        ]
        
        results = {}
        
        for test_name, test_func in tests:
            print(f"\n🔬 Running: {test_name}")
            try:
                results[test_name] = await test_func()
            except Exception as e:
                print(f"❌ {test_name} failed with exception: {e}")
                results[test_name] = False
        
        # Summary
        print("\n" + "=" * 50)
        print("📋 TEST SUMMARY")
        print("=" * 50)
        
        passed = 0
        total = len(results)
        
        for test_name, result in results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            print(f"{status} {test_name}")
            if result:
                passed += 1
        
        print(f"\n📊 Overall: {passed}/{total} tests passed")
        
        if passed == total:
            print("🎉 All tests passed! System is working correctly.")
        elif passed > total // 2:
            print("⚠️  Most tests passed. Some features may need attention.")
        else:
            print("🚨 Many tests failed. Please check backend configuration.")
        
        print("\n💡 Tips:")
        print("   - Make sure backend is running on http://localhost:8000")
        print("   - Check Spotify credentials in backend/.env")
        print("   - Ensure all dependencies are installed")

def main():
    """Main function"""
    print("🔧 System Test for Emotion Detection & Spotify Integration")
    print("⚠️  Make sure the backend server is running before starting tests")
    
    try:
        asyncio.run(run_tests())
    except KeyboardInterrupt:
        print("\n🛑 Tests interrupted by user")
    except Exception as e:
        print(f"❌ Test runner error: {e}")

if __name__ == "__main__":
    main()
