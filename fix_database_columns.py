"""
Fix SQLite Database - Add Missing Columns
Solves: "sqlalchemy.exc.OperationalError: no such column: user.face_encodings"

This script safely adds missing columns to your existing database without data loss.
"""

import os
import sys
from datetime import datetime

# Add project to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from sqlalchemy import inspect, text


def check_columns():
    """Check which columns exist in the user table"""
    
    app = create_app()
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        # Get existing columns
        existing_columns = [col['name'] for col in inspector.get_columns('user')]
        
        # Expected columns from model
        expected_columns = [
            'id',
            'username',
            'password_hash',
            'face_encodings',
            'face_registered',
            'registration_date',
            'encoding_count'
        ]
        
        print("=" * 70)
        print("DATABASE COLUMN ANALYSIS")
        print("=" * 70)
        print(f"\n📊 User Table Columns:")
        print("-" * 70)
        
        missing_columns = []
        
        for col in expected_columns:
            if col in existing_columns:
                print(f"  ✅ {col:<25} EXISTS")
            else:
                print(f"  ❌ {col:<25} MISSING")
                missing_columns.append(col)
        
        print("\n" + "=" * 70)
        
        if missing_columns:
            print(f"\n⚠️  Found {len(missing_columns)} missing column(s):")
            for col in missing_columns:
                print(f"   • {col}")
            return missing_columns
        else:
            print("\n✅ All columns exist! No migration needed.")
            return []


def add_missing_columns(columns_to_add):
    """Add missing columns to the user table"""
    
    app = create_app()
    
    with app.app_context():
        print("\n" + "=" * 70)
        print("ADDING MISSING COLUMNS")
        print("=" * 70)
        
        # Column definitions with SQL types
        column_definitions = {
            'face_encodings': 'TEXT',
            'face_registered': 'BOOLEAN DEFAULT 0',
            'registration_date': 'DATETIME',
            'encoding_count': 'INTEGER DEFAULT 0'
        }
        
        for column in columns_to_add:
            if column in column_definitions:
                sql_type = column_definitions[column]
                
                try:
                    # Execute ALTER TABLE command
                    sql = f'ALTER TABLE user ADD COLUMN {column} {sql_type}'
                    db.session.execute(text(sql))
                    db.session.commit()
                    
                    print(f"✅ Added column: {column} ({sql_type})")
                    
                except Exception as e:
                    if "duplicate column" in str(e).lower():
                        print(f"⏭️  Column '{column}' already exists, skipping")
                    else:
                        print(f"❌ Error adding '{column}': {e}")
                        db.session.rollback()
        
        # Update existing rows with default values
        print("\n📝 Updating existing rows with default values...")
        
        try:
            # Set defaults for existing users
            if 'face_registered' in columns_to_add:
                db.session.execute(text("""
                    UPDATE user 
                    SET face_registered = 0 
                    WHERE face_registered IS NULL
                """))
            
            if 'encoding_count' in columns_to_add:
                db.session.execute(text("""
                    UPDATE user 
                    SET encoding_count = 0 
                    WHERE encoding_count IS NULL
                """))
            
            if 'registration_date' in columns_to_add:
                db.session.execute(text(f"""
                    UPDATE user 
                    SET registration_date = datetime('now')
                    WHERE registration_date IS NULL
                """))
            
            db.session.commit()
            print("✅ Updated existing rows with defaults")
            
        except Exception as e:
            print(f"⚠️  Note: {e}")
            db.session.rollback()


def verify_fix():
    """Verify that all columns now exist"""
    
    print("\n" + "=" * 70)
    print("VERIFICATION")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        # Get all columns
        columns = inspector.get_columns('user')
        
        print(f"\n✅ User Table Schema (Total: {len(columns)} columns):")
        print("-" * 70)
        print(f"{'Column Name':<25} {'Type':<20} {'Nullable':<10} {'Default'}")
        print("-" * 70)
        
        for col in columns:
            col_name = col['name']
            col_type = str(col['type'])
            nullable = "YES" if col.get('nullable', True) else "NO"
            default = str(col.get('default', '-'))
            print(f"{col_name:<25} {col_type:<20} {nullable:<10} {default}")
        
        # Test query
        print("\n🧪 Testing database query...")
        from app.models import User
        
        try:
            # Try to query all users
            users = User.query.all()
            print(f"✅ Query successful! Found {len(users)} user(s)")
            
            if users:
                for user in users:
                    print(f"   • {user.username} (ID: {user.id})")
            
            # Try to access new columns
            test_user = User.query.first()
            if test_user:
                print(f"\n📊 Testing new columns for user '{test_user.username}':")
                print(f"   • face_encodings: {test_user.face_encodings is not None}")
                print(f"   • face_registered: {test_user.face_registered}")
                print(f"   • encoding_count: {test_user.encoding_count}")
                print(f"   • registration_date: {test_user.registration_date}")
            
            print("\n✅ All columns accessible!")
            
        except Exception as e:
            print(f"❌ Error testing query: {e}")
            return False
    
    return True


def main():
    """Main function to fix database"""
    
    print("\n" + "=" * 70)
    print(" " * 15 + "FIX DATABASE COLUMNS SCRIPT")
    print("=" * 70)
    print("\nThis script will add missing columns to your SQLite database.")
    print("Your existing data will NOT be lost.\n")
    
    # Step 1: Check current state
    print("\nStep 1: Checking current database state...")
    missing_columns = check_columns()
    
    if not missing_columns:
        print("\n✨ No action needed! Database is up to date.")
        return
    
    # Step 2: Confirm action
    print(f"\nStep 2: Ready to add {len(missing_columns)} missing column(s)")
    response = input("\nContinue? (yes/no): ")
    
    if response.lower() != 'yes':
        print("❌ Operation cancelled.")
        return
    
    # Step 3: Add columns
    print("\nStep 3: Adding missing columns...")
    add_missing_columns(missing_columns)
    
    # Step 4: Verify
    print("\nStep 4: Verifying fix...")
    success = verify_fix()
    
    if success:
        print("\n" + "=" * 70)
        print("✨ DATABASE FIXED SUCCESSFULLY!")
        print("=" * 70)
        print("\n✅ All columns added")
        print("✅ Existing data preserved")
        print("✅ Database ready to use")
        print("\nYou can now run your Flask app:")
        print("  python run.py")
        print("\n" + "=" * 70)
    else:
        print("\n⚠️  Fix completed but verification had issues.")
        print("Check the error messages above.")


if __name__ == '__main__':
    main()

