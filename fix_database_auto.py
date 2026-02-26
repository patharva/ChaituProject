"""
Automatic Database Fix - No Prompts
Adds missing columns to SQLite database automatically
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from sqlalchemy import inspect, text


def fix_database():
    """Automatically add missing columns"""
    
    print("\n" + "=" * 70)
    print("AUTOMATIC DATABASE FIX")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        inspector = inspect(db.engine)
        existing_columns = [col['name'] for col in inspector.get_columns('user')]
        
        print(f"\n✅ Current columns: {', '.join(existing_columns)}")
        
        # Define missing columns to add
        columns_to_add = {
            'face_encodings': 'TEXT',
            'face_registered': 'BOOLEAN DEFAULT 0',
            'registration_date': 'DATETIME',
            'encoding_count': 'INTEGER DEFAULT 0'
        }
        
        added_count = 0
        
        for column, sql_type in columns_to_add.items():
            if column not in existing_columns:
                try:
                    sql = f'ALTER TABLE user ADD COLUMN {column} {sql_type}'
                    db.session.execute(text(sql))
                    db.session.commit()
                    print(f"✅ Added column: {column}")
                    added_count += 1
                except Exception as e:
                    if "duplicate column" in str(e).lower():
                        print(f"⏭️  Column '{column}' already exists")
                    else:
                        print(f"❌ Error: {e}")
                        db.session.rollback()
        
        # Update existing rows
        if added_count > 0:
            try:
                db.session.execute(text("UPDATE user SET face_registered = 0 WHERE face_registered IS NULL"))
                db.session.execute(text("UPDATE user SET encoding_count = 0 WHERE encoding_count IS NULL"))
                db.session.execute(text("UPDATE user SET registration_date = datetime('now') WHERE registration_date IS NULL"))
                db.session.commit()
                print("✅ Updated existing rows")
            except:
                pass
        
        # Verify
        print("\n" + "=" * 70)
        print("VERIFICATION")
        print("=" * 70)
        
        from app.models import User
        
        try:
            users = User.query.all()
            print(f"✅ Database query successful! Found {len(users)} user(s)")
            
            if users:
                test_user = users[0]
                print(f"\n✅ Verified columns for '{test_user.username}':")
                print(f"   • face_encodings: {test_user.face_encodings is not None}")
                print(f"   • face_registered: {test_user.face_registered}")
                print(f"   • encoding_count: {test_user.encoding_count}")
                print(f"   • registration_date: {test_user.registration_date}")
            
            print("\n" + "=" * 70)
            print("✨ DATABASE FIXED SUCCESSFULLY!")
            print("=" * 70)
            print("\nYou can now run: python run.py")
            print("=" * 70 + "\n")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            print("\nTry running: python init_database.py --reset")


if __name__ == '__main__':
    fix_database()

