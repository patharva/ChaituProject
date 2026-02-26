"""
Example Usage of Advanced Face Recognition System
Demonstrates how to use the helper functions programmatically
"""

import cv2
import numpy as np
from app.utils.helper import FaceRecognitionHelper, encode_face, align_face, compare_faces
from app.utils.face_recognition_advanced import AdvancedFaceRecognition
from mtcnn import MTCNN

# ============================================================================
# Example 1: Basic Face Detection and Encoding
# ============================================================================

def example_basic_encoding():
    """
    Detect face in image, align it, and generate encoding
    """
    print("\n" + "="*60)
    print("Example 1: Basic Face Encoding")
    print("="*60)
    
    # Initialize helper
    helper = FaceRecognitionHelper(face_size=(160, 160))
    
    # Load image
    image = cv2.imread('test_face.jpg')
    
    if image is None:
        print("❌ Error: Could not load test_face.jpg")
        return None
    
    # Detect and process face
    encoding, metadata, message = helper.detect_and_process_face(image)
    
    if encoding is not None:
        print(f"✅ {message}")
        print(f"   Confidence: {metadata['confidence']:.2%}")
        print(f"   Encoding dimension: {metadata['encoding_dim']}")
        print(f"   Face bounding box: {metadata['bbox']}")
        return encoding
    else:
        print(f"❌ {message}")
        return None


# ============================================================================
# Example 2: Multi-Frame Registration Simulation
# ============================================================================

def example_multi_frame_registration():
    """
    Simulate registration with multiple frames
    """
    print("\n" + "="*60)
    print("Example 2: Multi-Frame Registration")
    print("="*60)
    
    face_rec = AdvancedFaceRecognition(use_facenet=False)
    
    # Simulate capturing multiple frames
    # In real app, these would come from webcam
    frame_paths = [
        'registration_frame_1.jpg',
        'registration_frame_2.jpg',
        'registration_frame_3.jpg',
        'registration_frame_4.jpg',
        'registration_frame_5.jpg',
    ]
    
    encodings = []
    
    for idx, frame_path in enumerate(frame_paths, 1):
        image = cv2.imread(frame_path)
        
        if image is None:
            print(f"⏭️  Frame {idx}: File not found, skipping...")
            continue
        
        # Convert to base64 (simulating webcam capture)
        import base64
        _, buffer = cv2.imencode('.jpg', image)
        base64_image = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode()}"
        
        # Process frame
        encoding, message, metadata = face_rec.process_image_from_base64(base64_image)
        
        if encoding is not None:
            encodings.append(encoding)
            print(f"✅ Frame {idx}: {message}")
            print(f"   Confidence: {metadata['confidence']:.2%}")
        else:
            print(f"❌ Frame {idx}: {message}")
    
    print(f"\n📊 Summary: Captured {len(encodings)} valid encodings")
    
    if len(encodings) >= 3:
        print("✅ Sufficient encodings for registration!")
        return encodings
    else:
        print("❌ Insufficient encodings (need at least 3)")
        return None


# ============================================================================
# Example 3: Face Verification with Threshold
# ============================================================================

def example_face_verification(stored_encodings, test_image_path):
    """
    Verify a test face against stored encodings
    """
    print("\n" + "="*60)
    print("Example 3: Face Verification")
    print("="*60)
    
    if not stored_encodings:
        print("❌ No stored encodings to compare against")
        return
    
    # Load test image
    test_image = cv2.imread(test_image_path)
    
    if test_image is None:
        print(f"❌ Error: Could not load {test_image_path}")
        return
    
    # Generate encoding for test image
    helper = FaceRecognitionHelper()
    test_encoding, metadata, message = helper.detect_and_process_face(test_image)
    
    if test_encoding is None:
        print(f"❌ Face processing failed: {message}")
        return
    
    print(f"✅ Test face processed: {message}")
    
    # Compare with stored encodings
    thresholds = [0.4, 0.5, 0.6, 0.7, 0.8]
    
    print("\n📊 Verification Results:")
    print(f"{'Threshold':<12} {'Match':<8} {'Distance':<12} {'Confidence':<12}")
    print("-" * 50)
    
    for threshold in thresholds:
        result = compare_faces(
            known_encodings=stored_encodings,
            test_encoding=test_encoding,
            threshold=threshold
        )
        
        match_symbol = "✅" if result['match'] else "❌"
        print(f"{threshold:<12.2f} {match_symbol:<8} {result['distance']:<12.3f} {result['confidence']:<12.1f}%")
    
    # Recommended threshold
    recommended_result = compare_faces(stored_encodings, test_encoding, threshold=0.6)
    
    print("\n" + "-" * 50)
    if recommended_result['match']:
        print(f"✅ VERIFICATION SUCCESSFUL")
        print(f"   Confidence: {recommended_result['confidence']:.1f}%")
        print(f"   Distance: {recommended_result['distance']:.3f}")
    else:
        print(f"❌ VERIFICATION FAILED")
        print(f"   Confidence: {recommended_result['confidence']:.1f}% (too low)")
        print(f"   Distance: {recommended_result['distance']:.3f} (exceeds threshold)")


# ============================================================================
# Example 4: Real-time Webcam Face Recognition
# ============================================================================

def example_realtime_webcam():
    """
    Demonstrate real-time face detection and validation from webcam
    Press 'c' to capture, 'q' to quit
    """
    print("\n" + "="*60)
    print("Example 4: Real-time Webcam Recognition")
    print("="*60)
    print("\nControls:")
    print("  'c' - Capture and process frame")
    print("  'q' - Quit")
    print("\nStarting webcam...\n")
    
    face_rec = AdvancedFaceRecognition(use_facenet=False)
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Error: Could not open webcam")
        return
    
    # Set camera resolution
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        
        if not ret:
            print("❌ Error reading frame")
            break
        
        frame_count += 1
        
        # Display FPS
        if frame_count % 30 == 0:
            print(f"📹 Streaming... (Frame {frame_count})")
        
        # Show frame
        cv2.imshow('Face Recognition - Press "c" to capture, "q" to quit', frame)
        
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord('c'):
            # Capture and process frame
            print("\n📸 Capturing frame...")
            
            # Validate frame
            is_valid, message, detection = face_rec.validate_face_frame(frame)
            
            if is_valid:
                print(f"✅ Validation: {message}")
                print(f"   Confidence: {detection['confidence']:.2%}")
                
                # Generate encoding
                aligned = face_rec.align_face(frame, detection)
                encoding = face_rec.encode_face(aligned)
                
                print(f"✅ Encoding generated: {len(encoding)} dimensions")
                
                # Draw rectangle around face
                x, y, w, h = detection['box']
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.imshow('Captured', frame)
                cv2.waitKey(2000)  # Show for 2 seconds
            else:
                print(f"❌ Validation failed: {message}")
        
        elif key == ord('q'):
            print("\n👋 Quitting...")
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("✅ Webcam closed")


# ============================================================================
# Example 5: Batch Processing
# ============================================================================

def example_batch_processing():
    """
    Process multiple images in batch
    """
    print("\n" + "="*60)
    print("Example 5: Batch Processing")
    print("="*60)
    
    import glob
    
    # Get all images in a directory
    image_paths = glob.glob('faces/*.jpg') + glob.glob('faces/*.png')
    
    if not image_paths:
        print("❌ No images found in 'faces/' directory")
        return
    
    print(f"Found {len(image_paths)} images to process\n")
    
    helper = FaceRecognitionHelper()
    results = []
    
    for idx, image_path in enumerate(image_paths, 1):
        print(f"Processing {idx}/{len(image_paths)}: {image_path}")
        
        image = cv2.imread(image_path)
        
        if image is None:
            print(f"  ⏭️  Skipped (could not load)\n")
            continue
        
        encoding, metadata, message = helper.detect_and_process_face(image)
        
        if encoding is not None:
            print(f"  ✅ {message}")
            print(f"  Confidence: {metadata['confidence']:.2%}\n")
            
            results.append({
                'path': image_path,
                'encoding': encoding,
                'metadata': metadata
            })
        else:
            print(f"  ❌ {message}\n")
    
    print("="*60)
    print(f"Successfully processed: {len(results)}/{len(image_paths)} images")
    print("="*60)
    
    return results


# ============================================================================
# Example 6: Testing Different Methods
# ============================================================================

def example_compare_methods():
    """
    Compare LBP+HOG+Gabor vs FaceNet (if available)
    """
    print("\n" + "="*60)
    print("Example 6: Comparing Encoding Methods")
    print("="*60)
    
    image = cv2.imread('test_face.jpg')
    
    if image is None:
        print("❌ Error: test_face.jpg not found")
        return
    
    # Method 1: Robust CV features
    print("\n1️⃣  Robust CV Features (LBP + HOG + Gabor)")
    face_rec_robust = AdvancedFaceRecognition(use_facenet=False)
    
    import base64
    _, buffer = cv2.imencode('.jpg', image)
    base64_image = f"data:image/jpeg;base64,{base64.b64encode(buffer).decode()}"
    
    encoding1, msg1, meta1 = face_rec_robust.process_image_from_base64(base64_image)
    
    if encoding1 is not None:
        print(f"   ✅ {msg1}")
        print(f"   Encoding dimension: {meta1['encoding_dim']}")
        print(f"   Confidence: {meta1['confidence']:.2%}")
    
    # Method 2: FaceNet (if available)
    print("\n2️⃣  FaceNet (Deep Learning)")
    try:
        face_rec_facenet = AdvancedFaceRecognition(use_facenet=True)
        encoding2, msg2, meta2 = face_rec_facenet.process_image_from_base64(base64_image)
        
        if encoding2 is not None:
            print(f"   ✅ {msg2}")
            print(f"   Encoding dimension: {meta2['encoding_dim']}")
            print(f"   Confidence: {meta2['confidence']:.2%}")
    except:
        print("   ⚠️  FaceNet model not available")
        print("   Download facenet_keras.h5 and place in app/models/")


# ============================================================================
# Main Function
# ============================================================================

def main():
    """
    Run all examples
    """
    print("\n" + "="*70)
    print(" "*15 + "ADVANCED FACE RECOGNITION EXAMPLES")
    print("="*70)
    
    # Example 1: Basic encoding
    encoding = example_basic_encoding()
    
    # Example 2: Multi-frame registration
    stored_encodings = example_multi_frame_registration()
    
    # Example 3: Verification
    if stored_encodings and encoding:
        example_face_verification(stored_encodings, 'test_face.jpg')
    
    # Example 4: Real-time webcam (uncomment to run)
    # example_realtime_webcam()
    
    # Example 5: Batch processing
    # example_batch_processing()
    
    # Example 6: Compare methods
    # example_compare_methods()
    
    print("\n" + "="*70)
    print(" "*20 + "Examples completed!")
    print("="*70 + "\n")


if __name__ == '__main__':
    import sys
    
    # Check if running with specific example
    if len(sys.argv) > 1:
        example_num = sys.argv[1]
        
        if example_num == '1':
            example_basic_encoding()
        elif example_num == '2':
            example_multi_frame_registration()
        elif example_num == '3':
            encoding = example_basic_encoding()
            stored = example_multi_frame_registration()
            if encoding and stored:
                example_face_verification(stored, 'test_face.jpg')
        elif example_num == '4':
            example_realtime_webcam()
        elif example_num == '5':
            example_batch_processing()
        elif example_num == '6':
            example_compare_methods()
        else:
            print(f"Unknown example: {example_num}")
            print("Usage: python example_usage.py [1-6]")
    else:
        # Run main examples
        main()

