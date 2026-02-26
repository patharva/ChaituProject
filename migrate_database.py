"""
Database Migration Script
Migrates from old single-encoding schema to new multi-encoding schema
Run this ONCE when upgrading to the advanced face recognition system
"""

from app import create_app, db
from sqlalchemy import text
import json
import sys

def migrate_database():
    """
    Migrate database schema and data from old to new format
    """
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("Database Migration: Single to Multi-Encoding System")
        print("=" * 60)
        
        try:
            # Check if new columns exist
            result = db.session.execute(text("""
                SELECT COUNT(*) as count FROM pragma_table_info('user') 
                WHERE name='face_encodings'
            """))
            
            column_exists = result.fetchone()[0] > 0
            
            if column_exists:
                print("\n⚠️  New schema already exists!")
                response = input("Do you want to re-run migration? (yes/no): ")
                if response.lower() != 'yes':
                    print("Migration cancelled.")
                    return
            
            print("\n📝 Step 1: Adding new columns...")
            
            # Add new columns if they don't exist
            try:
                db.session.execute(text("""
                    ALTER TABLE user ADD COLUMN face_encodings TEXT
                """))
                print("✅ Added column: face_encodings")
            except Exception as e:
                if "duplicate column name" in str(e).lower():
                    print("⏭️  Column face_encodings already exists")
                else:
                    raise
            
            try:
                db.session.execute(text("""
                    ALTER TABLE user ADD COLUMN encoding_count INTEGER DEFAULT 0
                """))
                print("✅ Added column: encoding_count")
            except Exception as e:
                if "duplicate column name" in str(e).lower():
                    print("⏭️  Column encoding_count already exists")
                else:
                    raise
            
            try:
                db.session.execute(text("""
                    ALTER TABLE user ADD COLUMN registration_date DATETIME
                """))
                print("✅ Added column: registration_date")
            except Exception as e:
                if "duplicate column name" in str(e).lower():
                    print("⏭️  Column registration_date already exists")
                else:
                    raise
            
            db.session.commit()
            
            print("\n📦 Step 2: Migrating existing face encodings...")
            
            # Get all users
            from app.models import User
            users = User.query.all()
            
            migrated_count = 0
            skipped_count = 0
            error_count = 0
            
            for user in users:
                try:
                    # Check if old face_encoding column exists and has data
                    result = db.session.execute(text(f"""
                        SELECT face_encoding FROM user WHERE id = {user.id}
                    """))
                    
                    row = result.fetchone()
                    
                    if row and row[0]:  # Has old encoding
                        old_encoding = row[0]
                        
                        # Check if already migrated
                        if user.face_encodings:
                            print(f"⏭️  User '{user.username}' already migrated")
                            skipped_count += 1
                            continue
                        
                        try:
                            # Parse old encoding
                            encoding_data = json.loads(old_encoding)
                            
                            # Convert to list format (single encoding becomes list of one)
                            new_encodings = json.dumps([encoding_data])
                            
                            # Update user
                            db.session.execute(text(f"""
                                UPDATE user 
                                SET face_encodings = :encodings,
                                    encoding_count = 1,
                                    registration_date = datetime('now')
                                WHERE id = :user_id
                            """), {'encodings': new_encodings, 'user_id': user.id})
                            
                            migrated_count += 1
                            print(f"✅ Migrated user: {user.username}")
                            
                        except json.JSONDecodeError as e:
                            print(f"⚠️  Warning: Could not parse encoding for user '{user.username}': {e}")
                            error_count += 1
                    else:
                        skipped_count += 1
                        
                except Exception as e:
                    # Old column might not exist - this is fine
                    if "no such column" in str(e).lower():
                        print(f"ℹ️  User '{user.username}' has no old encoding data")
                        skipped_count += 1
                    else:
                        print(f"❌ Error migrating user '{user.username}': {e}")
                        error_count += 1
            
            db.session.commit()
            
            print("\n" + "=" * 60)
            print("Migration Summary:")
            print("=" * 60)
            print(f"✅ Successfully migrated: {migrated_count} users")
            print(f"⏭️  Skipped (already migrated or no data): {skipped_count} users")
            
            if error_count > 0:
                print(f"❌ Errors: {error_count} users")
            
            print("\n✨ Migration completed successfully!")
            print("\n📋 Next steps:")
            print("   1. Backup your database: cp instance/site.db instance/site.db.backup")
            print("   2. Test the application: python run.py")
            print("   3. Existing users can log in with their old single encoding")
            print("   4. New users will have multi-encoding registration")
            print("\n" + "=" * 60)
            
        except Exception as e:
            print(f"\n❌ Migration failed: {e}")
            print("\nRolling back changes...")
            db.session.rollback()
            sys.exit(1)


if __name__ == '__main__':
    print("\n⚠️  WARNING: This will modify your database!")
    print("Please backup your database before continuing.")
    print(f"Database location: instance/site.db\n")
    
    response = input("Have you backed up your database? (yes/no): ")
    
    if response.lower() != 'yes':
        print("\n❌ Migration cancelled. Please backup your database first:")
        print("   cp instance/site.db instance/site.db.backup")
        sys.exit(0)
    
    migrate_database()

