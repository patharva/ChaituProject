"""
Database Initialization Script
Run this to create/reset the SQLite database with all tables
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models import User, File


def init_database(reset=False):
    """
    Initialize the database
    
    Args:
        reset (bool): If True, drops all tables before creating
    """
    
    print("=" * 70)
    print(" " * 20 + "DATABASE INITIALIZATION")
    print("=" * 70)
    
    # Create app instance
    app = create_app()
    
    with app.app_context():
        
        # Get database path
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        db_path = db_uri.replace('sqlite:///', '')
        
        print(f"\n📂 Database Location: {db_path}")
        print(f"📊 Database Engine: SQLite")
        
        # Reset database if requested
        if reset:
            print("\n⚠️  WARNING: Dropping all existing tables...")
            response = input("Are you sure? This will delete all data! (yes/no): ")
            if response.lower() == 'yes':
                db.drop_all()
                print("✅ All tables dropped")
            else:
                print("❌ Reset cancelled")
                return
        
        # Create all tables
        print("\n🔨 Creating database tables...")
        db.create_all()
        
        # Get list of created tables
        tables = list(db.metadata.tables.keys())
        
        print("\n✅ Database initialized successfully!")
        print(f"\n📋 Created Tables ({len(tables)}):")
        for table in tables:
            # Get table info
            table_obj = db.metadata.tables[table]
            column_count = len(table_obj.columns)
            print(f"   • {table} ({column_count} columns)")
        
        # Display User table schema
        print("\n" + "=" * 70)
        print("USER TABLE SCHEMA")
        print("=" * 70)
        user_table = db.metadata.tables['user']
        print(f"\n{'Column':<20} {'Type':<25} {'Nullable':<10} {'Default'}")
        print("-" * 70)
        for column in user_table.columns:
            col_type = str(column.type)
            nullable = "NULL" if column.nullable else "NOT NULL"
            default = str(column.default.arg) if column.default else "-"
            print(f"{column.name:<20} {col_type:<25} {nullable:<10} {default}")
        
        # Verify database file exists
        if os.path.exists(db_path):
            file_size = os.path.getsize(db_path)
            print(f"\n✅ Database file created: {file_size} bytes")
        
        # Check if any users exist
        user_count = User.query.count()
        print(f"\n👥 Current users in database: {user_count}")
        
        print("\n" + "=" * 70)
        print("✨ DATABASE READY TO USE!")
        print("=" * 70)
        print("\nNext steps:")
        print("  1. Run your Flask app: python run.py")
        print("  2. Register a new user at: http://localhost:5001/register")
        print("  3. Login at: http://localhost:5001/login")
        print("\nTo access Flask shell with database:")
        print("  flask shell")
        print("\n")


def create_test_user():
    """Create a test user for development"""
    
    print("\n" + "=" * 70)
    print("CREATE TEST USER")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        # Check if test user exists
        test_user = User.query.filter_by(username='testuser').first()
        
        if test_user:
            print("\n⚠️  Test user 'testuser' already exists!")
            return
        
        # Create new test user
        user = User(username='testuser')
        user.set_password('password123')
        
        db.session.add(user)
        db.session.commit()
        
        print(f"\n✅ Test user created successfully!")
        print(f"   Username: testuser")
        print(f"   Password: password123")
        print(f"   ID: {user.id}")
        print(f"   Registration Date: {user.registration_date}")
        print(f"\n⚠️  Note: This is for testing only. Delete before production!")


def verify_database():
    """Verify database setup and show stats"""
    
    print("\n" + "=" * 70)
    print("DATABASE VERIFICATION")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        db_uri = app.config['SQLALCHEMY_DATABASE_URI']
        db_path = db_uri.replace('sqlite:///', '')
        
        # Check if database exists
        if not os.path.exists(db_path):
            print("\n❌ Database file does not exist!")
            print(f"   Expected location: {db_path}")
            print("\n Run: python init_database.py")
            return
        
        print(f"\n✅ Database file exists: {db_path}")
        print(f"   Size: {os.path.getsize(db_path)} bytes")
        
        # Check tables
        print(f"\n📊 Database Statistics:")
        print("-" * 70)
        
        # User table
        user_count = User.query.count()
        users_with_face = User.query.filter_by(face_registered=True).count()
        print(f"   Users (total):          {user_count}")
        print(f"   Users with face data:   {users_with_face}")
        
        if user_count > 0:
            print(f"\n   Recent Users:")
            recent_users = User.query.order_by(User.registration_date.desc()).limit(5).all()
            for user in recent_users:
                face_status = "✓" if user.face_registered else "✗"
                print(f"     [{face_status}] {user.username} - {user.registration_date.strftime('%Y-%m-%d %H:%M')}")
        
        # File table
        file_count = File.query.count()
        print(f"\n   Files uploaded:         {file_count}")
        
        print("\n✅ Database is working correctly!")


if __name__ == '__main__':
    """
    Run from command line with options
    
    Usage:
        python init_database.py              # Initialize database
        python init_database.py --reset      # Reset and recreate database
        python init_database.py --test-user  # Create test user
        python init_database.py --verify     # Verify database
    """
    
    import argparse
    
    parser = argparse.ArgumentParser(description='Initialize Flask SQLite database')
    parser.add_argument('--reset', action='store_true', help='Drop and recreate all tables')
    parser.add_argument('--test-user', action='store_true', help='Create a test user')
    parser.add_argument('--verify', action='store_true', help='Verify database setup')
    
    args = parser.parse_args()
    
    if args.verify:
        verify_database()
    elif args.test_user:
        create_test_user()
    else:
        init_database(reset=args.reset)

