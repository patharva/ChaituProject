"""
Test Face Recognition - Check if system properly rejects different people
Run this to verify your face recognition is working correctly
"""

from app import create_app, db
from app.models import User
from app.utils.facenet_recognition import FaceNetRecognition
import numpy as np

def test_face_recognition():
    """Test if face recognition properly distinguishes between different people"""
    
    print("\n" + "="*70)
    print("🧪 FACE RECOGNITION TEST")
    print("="*70)
    
    app = create_app()
    
    with app.app_context():
        # Get all users with face data
        users = User.query.filter_by(face_registered=True).all()
        
        if len(users) < 1:
            print("❌ No users with face data found!")
            print("   Register at least one user first: http://localhost:5001/register")
            return
        
        print(f"\n✅ Found {len(users)} user(s) with face registration:")
        for user in users:
            print(f"   • {user.username} ({user.encoding_count} embeddings)")
        
        # Test 1: Check if embeddings are valid
        print("\n" + "-"*70)
        print("📊 TEST 1: Embedding Quality Check")
        print("-"*70)
        
        for user in users:
            encodings = user.get_face_encodings()
            if not encodings:
                print(f"❌ {user.username}: No encodings found!")
                continue
            
            mean_emb = np.array(encodings[0])
            norm = np.linalg.norm(mean_emb)
            
            print(f"\n👤 User: {user.username}")
            print(f"   Embedding count: {len(encodings)}")
            print(f"   Embedding dimension: {len(mean_emb)}")
            print(f"   Embedding norm: {norm:.4f}")
            
            if abs(norm - 1.0) < 0.01:
                print(f"   ✅ Properly normalized (expected: ~1.0)")
            else:
                print(f"   ⚠️ May not be normalized correctly (expected: ~1.0)")
            
            # Check for NaN or zero values
            if np.isnan(mean_emb).any():
                print(f"   ❌ Contains NaN values - INVALID!")
            elif np.all(mean_emb == 0):
                print(f"   ❌ All zeros - INVALID!")
            else:
                print(f"   ✅ Valid embedding data")
        
        # Test 2: Self-similarity test
        if len(users) >= 1:
            print("\n" + "-"*70)
            print("🔍 TEST 2: Self-Similarity Test")
            print("-"*70)
            print("Testing if different embeddings from same user match each other...")
            
            face_rec = FaceNetRecognition()
            
            for user in users[:3]:  # Test first 3 users
                encodings = user.get_face_encodings()
                if len(encodings) < 2:
                    print(f"\n⚠️ {user.username}: Only 1 embedding, skipping self-test")
                    continue
                
                mean_emb = np.array(encodings[0], dtype=np.float32)
                
                # Test against other embeddings from same person
                similarities = []
                for i in range(1, min(4, len(encodings))):  # Test up to 3 embeddings
                    other_emb = np.array(encodings[i], dtype=np.float32)
                    similarity = face_rec.cosine_similarity(mean_emb, other_emb)
                    similarities.append(similarity)
                
                avg_similarity = np.mean(similarities)
                
                print(f"\n👤 User: {user.username}")
                print(f"   Similarities with own embeddings: {similarities}")
                print(f"   Average: {avg_similarity:.4f}")
                print(f"   Threshold: {face_rec.similarity_threshold:.2f}")
                
                if avg_similarity >= face_rec.similarity_threshold:
                    print(f"   ✅ PASS - Own embeddings match (as expected)")
                else:
                    print(f"   ❌ FAIL - Own embeddings don't match! (possible issue)")
        
        # Test 3: Cross-user similarity test
        if len(users) >= 2:
            print("\n" + "-"*70)
            print("🔒 TEST 3: Cross-User Similarity Test (Security Check)")
            print("-"*70)
            print("Testing if different users are properly rejected...")
            
            face_rec = FaceNetRecognition()
            
            # Compare first user with all others
            user1 = users[0]
            emb1 = np.array(user1.get_face_encodings()[0], dtype=np.float32)
            
            for user2 in users[1:]:
                emb2 = np.array(user2.get_face_encodings()[0], dtype=np.float32)
                similarity = face_rec.cosine_similarity(emb1, emb2)
                
                print(f"\n👥 {user1.username} vs {user2.username}:")
                print(f"   Similarity: {similarity:.4f}")
                print(f"   Threshold: {face_rec.similarity_threshold:.2f}")
                
                if similarity < face_rec.similarity_threshold:
                    print(f"   ✅ PASS - Different users properly rejected")
                else:
                    print(f"   ❌ FAIL - Different users accepted! SECURITY ISSUE!")
                    print(f"   ⚠️ Recommendation: Increase threshold to 0.75 or 0.8")
        
        # Summary
        print("\n" + "="*70)
        print("📋 SUMMARY & RECOMMENDATIONS")
        print("="*70)
        
        face_rec = FaceNetRecognition()
        print(f"\n⚙️ Current Configuration:")
        print(f"   Similarity Threshold: {face_rec.similarity_threshold:.2f} ({face_rec.similarity_threshold*100:.0f}%)")
        print(f"   Detection Confidence: {face_rec.detection_threshold:.2f} ({face_rec.detection_threshold*100:.0f}%)")
        print(f"   FaceNet Model: {'✅ Loaded' if face_rec.facenet_model else '❌ Not Loaded'}")
        
        print(f"\n💡 Threshold Guidelines:")
        print(f"   0.50-0.60: Very lenient (may accept wrong people) ⚠️")
        print(f"   0.65-0.70: Balanced (current recommendation) ✅")
        print(f"   0.75-0.80: Strict (high security, may reject in poor lighting) 🔒")
        print(f"   0.85+: Very strict (may reject same person) ⚠️")
        
        print(f"\n🔧 To change threshold, edit:")
        print(f"   File: app/utils/facenet_recognition.py")
        print(f"   Line: self.similarity_threshold = 0.7  # Change this value")
        
        print("\n" + "="*70)
        print("✅ Test Complete!")
        print("="*70 + "\n")

if __name__ == '__main__':
    test_face_recognition()

