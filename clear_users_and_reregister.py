"""
Clear all users with face data and start fresh
This fixes the embedding dimension mismatch issue
"""

from app import create_app, db
from app.models import User, LoginHistory

def clear_face_data():
    """Remove all users with face data to fix dimension mismatch"""
    
    app = create_app()
    
    with app.app_context():
        print("\n" + "="*70)
        print("🗑️  CLEARING OLD FACE DATA")
        print("="*70)
        
        # Get all users
        users = User.query.all()
        
        if not users:
            print("\n✅ No users found in database")
            return
        
        print(f"\n📊 Found {len(users)} user(s):")
        for user in users:
            enc_count = user.encoding_count if user.face_registered else 0
            print(f"   • {user.username} - {enc_count} encodings")
        
        # Ask for confirmation
        print("\n⚠️  WARNING: This will DELETE ALL USERS!")
        print("   You will need to re-register everyone.")
        response = input("\n   Type 'DELETE' to confirm: ")
        
        if response != 'DELETE':
            print("\n❌ Cancelled. No changes made.")
            return
        
        # Delete all users
        deleted = 0
        for user in users:
            username = user.username
            db.session.delete(user)
            deleted += 1
            print(f"   ✅ Deleted user: {username}")
        
        # Commit changes
        db.session.commit()
        
        print(f"\n✅ Successfully deleted {deleted} user(s)")
        print("\n" + "="*70)
        print("📝 NEXT STEPS:")
        print("="*70)
        print("\n1. Go to: http://localhost:5001/register")
        print("2. Create NEW account")
        print("3. Register your face (10 frames)")
        print("4. Test login\n")

if __name__ == '__main__':
    clear_face_data()

