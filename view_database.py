"""
View Database Contents
Shows all users, their face data, and login history
"""

from app import create_app, db
from app.models import User, LoginHistory
import numpy as np

def view_database():
    """Display all database contents"""
    
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*70)
        print("📊 DATABASE VIEWER")
        print("="*70)
        print(f"\n📁 Database location: instance/site.db\n")
        
        # Show users
        users = User.query.all()
        
        if not users:
            print("❌ No users found in database\n")
            return
        
        print(f"👥 USERS ({len(users)} total):")
        print("-"*70)
        
        for idx, user in enumerate(users, 1):
            print(f"\n{idx}. Username: {user.username}")
            print(f"   User ID: {user.id}")
            print(f"   Registered: {user.registration_date}")
            print(f"   Face Registered: {'✅ Yes' if user.face_registered else '❌ No'}")
            
            if user.face_registered:
                encodings = user.get_face_encodings()
                if encodings:
                    print(f"   Encoding Count: {len(encodings)}")
                    
                    # Check first embedding dimension
                    first_emb = np.array(encodings[0])
                    print(f"   Embedding Dimension: {len(first_emb)}")
                    print(f"   Embedding Norm: {np.linalg.norm(first_emb):.4f}")
                    
                    # Check if dimension is correct
                    if len(first_emb) == 128:
                        print(f"   Status: ✅ CORRECT (128-d)")
                    else:
                        print(f"   Status: ❌ WRONG! (Expected 128-d, got {len(first_emb)}-d)")
                        print(f"   ⚠️  This user needs to RE-REGISTER!")
                else:
                    print(f"   Status: ❌ No encodings found")
        
        # Show recent login history
        print("\n" + "-"*70)
        print("📝 RECENT LOGIN HISTORY (Last 10):")
        print("-"*70)
        
        history = LoginHistory.query.order_by(LoginHistory.login_time.desc()).limit(10).all()
        
        if not history:
            print("\n   No login history found")
        else:
            for entry in history:
                user = User.query.get(entry.user_id)
                username = user.username if user else "Unknown"
                status_icon = "✅" if entry.login_status == "SUCCESS" else "❌"
                
                print(f"\n   {status_icon} {entry.login_time}")
                print(f"      User: {username}")
                print(f"      Status: {entry.login_status}")
                if entry.confidence_score:
                    print(f"      Confidence: {entry.confidence_score:.1f}%")
                if entry.failure_reason:
                    print(f"      Reason: {entry.failure_reason}")
                print(f"      IP: {entry.ip_address}")
        
        print("\n" + "="*70)
        print("✅ Database view complete")
        print("="*70 + "\n")

if __name__ == '__main__':
    view_database()

