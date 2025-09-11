#!/usr/bin/env python3
"""
Comprehensive Accuracy Testing for Emotion Detection Project
"""

import requests
import json
import os
import time
import cv2
import numpy as np
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pandas as pd

class EmotionDetectionAccuracyTester:
    def __init__(self, backend_url="http://localhost:8000"):
        self.backend_url = backend_url
        self.emotion_labels = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']
        self.test_results = []
        
    def check_backend_connection(self):
        """Check if backend is running"""
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print("✅ Backend Status:")
                print(f"   - API: {data.get('api_status', 'unknown')}")
                print(f"   - Model Loaded: {data.get('model_loaded', False)}")
                print(f"   - Spotify Connected: {data.get('spotify_connected', False)}")
                return True
            else:
                print(f"❌ Backend responding with status: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Backend connection failed: {e}")
            print("💡 Make sure to start backend with: python backend/main.py")
            return False
    
    def test_single_image(self, image_path, expected_emotion=None):
        """Test emotion detection on a single image"""
        try:
            with open(image_path, 'rb') as f:
                files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
                response = requests.post(f"{self.backend_url}/detect-emotion", files=files, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result['status'] == 'success' and result['faces']:
                    # Get the face with highest confidence
                    best_face = max(result['faces'], key=lambda x: x['confidence'])
                    predicted_emotion = best_face['emotion']
                    confidence = best_face['confidence']
                    
                    test_result = {
                        'image': os.path.basename(image_path),
                        'predicted_emotion': predicted_emotion,
                        'confidence': confidence,
                        'expected_emotion': expected_emotion,
                        'correct': predicted_emotion.lower() == expected_emotion.lower() if expected_emotion else None,
                        'faces_detected': len(result['faces'])
                    }
                    
                    self.test_results.append(test_result)
                    return test_result
                else:
                    print(f"❌ No faces detected in {os.path.basename(image_path)}")
                    return None
            else:
                print(f"❌ API Error for {os.path.basename(image_path)}: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error testing {os.path.basename(image_path)}: {e}")
            return None
    
    def test_webcam_accuracy(self, duration_seconds=30):
        """Test webcam emotion detection accuracy over time"""
        print(f"🎥 Testing webcam accuracy for {duration_seconds} seconds...")
        print("📝 Make different facial expressions and note them down")
        
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("❌ Cannot open webcam")
            return
        
        start_time = time.time()
        frame_count = 0
        detection_results = []
        
        while time.time() - start_time < duration_seconds:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert frame to base64
            _, buffer = cv2.imencode('.jpg', frame)
            import base64
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            try:
                response = requests.post(
                    f"{self.backend_url}/detect-emotion-frame",
                    json={"image": f"data:image/jpeg;base64,{img_base64}"},
                    timeout=5
                )
                
                if response.status_code == 200:
                    result = response.json()
                    if result['status'] == 'success' and result['faces']:
                        best_face = max(result['faces'], key=lambda x: x['confidence'])
                        detection_results.append({
                            'timestamp': time.time() - start_time,
                            'emotion': best_face['emotion'],
                            'confidence': best_face['confidence']
                        })
                        
                        # Display on frame
                        emotion = best_face['emotion']
                        confidence = best_face['confidence']
                        cv2.putText(frame, f"{emotion}: {confidence:.2f}", 
                                  (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            except:
                pass
            
            cv2.imshow('Webcam Accuracy Test', frame)
            frame_count += 1
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        # Analyze results
        if detection_results:
            df = pd.DataFrame(detection_results)
            print(f"\n📊 Webcam Test Results:")
            print(f"   - Total frames: {frame_count}")
            print(f"   - Successful detections: {len(detection_results)}")
            print(f"   - Detection rate: {len(detection_results)/frame_count*100:.1f}%")
            print(f"   - Average confidence: {df['confidence'].mean():.3f}")
            print(f"   - Emotion distribution:")
            for emotion, count in df['emotion'].value_counts().items():
                print(f"     {emotion}: {count} times ({count/len(df)*100:.1f}%)")
        
        return detection_results
    
    def test_image_folder(self, folder_path):
        """Test all images in a folder (organized by emotion subfolders)"""
        folder_path = Path(folder_path)
        if not folder_path.exists():
            print(f"❌ Folder not found: {folder_path}")
            return
        
        print(f"📂 Testing images in: {folder_path}")
        
        # Test images organized in emotion subfolders
        for emotion_folder in folder_path.iterdir():
            if emotion_folder.is_dir() and emotion_folder.name.lower() in [e.lower() for e in self.emotion_labels]:
                expected_emotion = emotion_folder.name.lower()
                print(f"\n📁 Testing {expected_emotion} images...")
                
                image_files = list(emotion_folder.glob("*.jpg")) + list(emotion_folder.glob("*.png")) + list(emotion_folder.glob("*.jpeg"))
                
                for image_file in image_files:
                    result = self.test_single_image(str(image_file), expected_emotion)
                    if result:
                        status = "✅" if result['correct'] else "❌"
                        print(f"   {status} {result['image']}: {result['predicted_emotion']} ({result['confidence']:.3f})")
    
    def calculate_accuracy_metrics(self):
        """Calculate comprehensive accuracy metrics"""
        if not self.test_results:
            print("❌ No test results available")
            return
        
        # Filter results with expected emotions
        labeled_results = [r for r in self.test_results if r['expected_emotion'] is not None]
        
        if not labeled_results:
            print("❌ No labeled test data available")
            return
        
        # Calculate metrics
        y_true = [r['expected_emotion'].lower() for r in labeled_results]
        y_pred = [r['predicted_emotion'].lower() for r in labeled_results]
        
        overall_accuracy = accuracy_score(y_true, y_pred)
        
        print(f"\n📊 ACCURACY METRICS")
        print("=" * 50)
        print(f"Overall Accuracy: {overall_accuracy:.3f} ({overall_accuracy*100:.1f}%)")
        print(f"Total Test Images: {len(labeled_results)}")
        print(f"Correct Predictions: {sum(r['correct'] for r in labeled_results)}")
        
        # Average confidence
        avg_confidence = np.mean([r['confidence'] for r in self.test_results])
        print(f"Average Confidence: {avg_confidence:.3f}")
        
        # Classification report
        print(f"\n📋 DETAILED CLASSIFICATION REPORT")
        print("=" * 50)
        print(classification_report(y_true, y_pred, target_names=self.emotion_labels))
        
        # Confusion matrix
        self.plot_confusion_matrix(y_true, y_pred)
        
        return {
            'overall_accuracy': overall_accuracy,
            'total_images': len(labeled_results),
            'correct_predictions': sum(r['correct'] for r in labeled_results),
            'average_confidence': avg_confidence
        }
    
    def plot_confusion_matrix(self, y_true, y_pred):
        """Plot confusion matrix"""
        cm = confusion_matrix(y_true, y_pred, labels=[e.lower() for e in self.emotion_labels])
        
        plt.figure(figsize=(10, 8))
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                   xticklabels=self.emotion_labels,
                   yticklabels=self.emotion_labels)
        plt.title('Emotion Detection Confusion Matrix')
        plt.xlabel('Predicted Emotion')
        plt.ylabel('True Emotion')
        plt.tight_layout()
        plt.savefig('confusion_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        print("💾 Confusion matrix saved as 'confusion_matrix.png'")
    
    def benchmark_performance(self):
        """Benchmark system performance"""
        print("\n⚡ PERFORMANCE BENCHMARK")
        print("=" * 50)
        
        # Test API response time
        test_image_path = "test_images/sample.jpg"
        if not os.path.exists(test_image_path):
            # Create a simple test image
            test_img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
            cv2.imwrite(test_image_path, test_img)
        
        # Measure response times
        response_times = []
        for i in range(10):
            start_time = time.time()
            try:
                with open(test_image_path, 'rb') as f:
                    files = {'file': ('test.jpg', f, 'image/jpeg')}
                    response = requests.post(f"{self.backend_url}/detect-emotion", files=files, timeout=10)
                end_time = time.time()
                
                if response.status_code == 200:
                    response_times.append(end_time - start_time)
            except:
                pass
        
        if response_times:
            avg_response_time = np.mean(response_times)
            print(f"Average Response Time: {avg_response_time:.3f} seconds")
            print(f"Min Response Time: {min(response_times):.3f} seconds")
            print(f"Max Response Time: {max(response_times):.3f} seconds")
            print(f"Throughput: {1/avg_response_time:.1f} requests/second")
    
    def generate_accuracy_report(self):
        """Generate comprehensive accuracy report"""
        print("\n📝 GENERATING ACCURACY REPORT")
        print("=" * 60)
        
        if not self.check_backend_connection():
            return
        
        # Test various scenarios
        print("\n1. Testing model performance...")
        metrics = self.calculate_accuracy_metrics()
        
        print("\n2. Running performance benchmark...")
        self.benchmark_performance()
        
        print("\n3. Testing system reliability...")
        # Add more tests here
        
        print(f"\n📄 FINAL ACCURACY SUMMARY")
        print("=" * 60)
        
        if metrics:
            print(f"✅ Model Accuracy: {metrics['overall_accuracy']*100:.1f}%")
            print(f"✅ Average Confidence: {metrics['average_confidence']:.3f}")
            print(f"✅ Test Coverage: {metrics['total_images']} images")
            
            # Grade the system
            accuracy_grade = self.grade_accuracy(metrics['overall_accuracy'])
            print(f"🏆 System Grade: {accuracy_grade}")
        
        print(f"\n💡 RECOMMENDATIONS:")
        self.provide_recommendations(metrics if metrics else {})
    
    def grade_accuracy(self, accuracy):
        """Grade the system accuracy"""
        if accuracy >= 0.9:
            return "A+ (Excellent)"
        elif accuracy >= 0.8:
            return "A (Very Good)"
        elif accuracy >= 0.7:
            return "B (Good)"
        elif accuracy >= 0.6:
            return "C (Average)"
        else:
            return "D (Needs Improvement)"
    
    def provide_recommendations(self, metrics):
        """Provide improvement recommendations"""
        if not metrics:
            print("   - Ensure backend is running and test with labeled data")
            return
        
        accuracy = metrics.get('overall_accuracy', 0)
        confidence = metrics.get('average_confidence', 0)
        
        if accuracy < 0.7:
            print("   - Consider retraining model with more data")
            print("   - Improve data preprocessing pipeline")
            print("   - Add data augmentation techniques")
        
        if confidence < 0.7:
            print("   - Review model architecture")
            print("   - Fine-tune model parameters")
            print("   - Consider ensemble methods")
        
        if accuracy >= 0.8:
            print("   - System performing well!")
            print("   - Consider deploying to production")
            print("   - Monitor performance in real-world scenarios")

def main():
    """Main testing function"""
    tester = EmotionDetectionAccuracyTester()
    
    print("🧪 EMOTION DETECTION ACCURACY TESTER")
    print("=" * 60)
    
    # Check backend
    if not tester.check_backend_connection():
        return
    
    print("\nChoose testing mode:")
    print("1. Quick accuracy test (manual)")
    print("2. Test image folder")
    print("3. Webcam accuracy test")
    print("4. Full accuracy report")
    print("5. Performance benchmark only")
    
    try:
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == "1":
            print("\n📷 Manual testing mode")
            print("Upload images through the web interface and compare results")
            
        elif choice == "2":
            folder_path = input("Enter path to test images folder: ").strip()
            tester.test_image_folder(folder_path)
            tester.calculate_accuracy_metrics()
            
        elif choice == "3":
            duration = int(input("Enter test duration in seconds (default 30): ") or "30")
            tester.test_webcam_accuracy(duration)
            
        elif choice == "4":
            # Test with sample data first
            print("Testing with available data...")
            tester.generate_accuracy_report()
            
        elif choice == "5":
            tester.benchmark_performance()
        
        else:
            print("Invalid choice")
    
    except KeyboardInterrupt:
        print("\n\n👋 Testing interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")

if __name__ == "__main__":
    main()
