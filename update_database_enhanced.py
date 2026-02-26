"""
Update Database for Enhanced Features
Adds new tables and columns for vault, blockchain, login history
"""

import os
import sys
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from sqlalchemy import text, inspect


def update_database():
    """Add new tables and columns"""
    
    print("=" * 70)
    print("DATABASE UPDATE - Enhanced Features")
    print("=" * 70)
    
    app = create_app()
    
    with app.app_context():
        inspector = inspect(db.engine)
        
        # Step 1: Add new columns to user table
        print("\n📝 Step 1: Adding new columns to User table...")
        
        user_columns = [col['name'] for col in inspector.get_columns('user')]
        
        new_user_columns = {
            'email': 'VARCHAR(255)',
            'role': "VARCHAR(50) DEFAULT 'user'",
            'avatar_path': 'VARCHAR(500)',
            'is_approved': 'BOOLEAN DEFAULT 1',
            'storage_quota': 'INTEGER DEFAULT 104857600',
            'storage_used': 'INTEGER DEFAULT 0'
        }
        
        for column, col_type in new_user_columns.items():
            if column not in user_columns:
                try:
                    db.session.execute(text(f'ALTER TABLE user ADD COLUMN {column} {col_type}'))
                    db.session.commit()
                    print(f"  ✅ Added: {column}")
                except Exception as e:
                    if "duplicate column" not in str(e).lower():
                        print(f"  ⚠️  Error: {column} - {e}")
            else:
                print(f"  ⏭️  Exists: {column}")
        
        # Step 2: Create new tables
        print("\n📝 Step 2: Creating new tables...")
        
        existing_tables = inspector.get_table_names()
        
        # Create all tables (will skip existing)
        db.create_all()
        
        new_tables = ['encrypted_file', 'login_history', 'blockchain_block']
        
        for table in new_tables:
            if table in existing_tables:
                print(f"  ⏭️  Table '{table}' already exists")
            else:
                print(f"  ✅ Created table: {table}")
        
        # Step 3: Initialize blockchain
        print("\n📝 Step 3: Initializing blockchain...")
        
        from app.utils.blockchain_audit import blockchain
        
        try:
            genesis = blockchain.create_genesis_block()
            print(f"  ✅ Genesis block created (Index: {genesis.block_index})")
        except Exception as e:
            print(f"  ⏭️  Genesis block already exists")
        
        # Step 4: Verify
        print("\n📝 Step 4: Verification...")
        
        from app.models import User, EncryptedFile, LoginHistory, BlockchainBlock
        
        user_count = User.query.count()
        file_count = EncryptedFile.query.count()
        history_count = LoginHistory.query.count()
        blockchain_count = BlockchainBlock.query.count()
        
        print(f"  ✅ Users: {user_count}")
        print(f"  ✅ Encrypted Files: {file_count}")
        print(f"  ✅ Login History: {history_count}")
        print(f"  ✅ Blockchain Blocks: {blockchain_count}")
        
        # Display schema
        print("\n" + "=" * 70)
        print("DATABASE SCHEMA")
        print("=" * 70)
        
        all_tables = inspector.get_table_names()
        print(f"\n📊 Total Tables: {len(all_tables)}")
        for table in all_tables:
            columns = inspector.get_columns(table)
            print(f"\n  {table} ({len(columns)} columns):")
            for col in columns[:5]:  # Show first 5
                print(f"    • {col['name']}: {col['type']}")
            if len(columns) > 5:
                print(f"    ... and {len(columns) - 5} more")
        
        print("\n" + "=" * 70)
        print("✨ DATABASE UPDATED SUCCESSFULLY!")
        print("=" * 70)
        print("\nNew Features Available:")
        print("  ✅ Secure File Vault (/vault)")
        print("  ✅ User Profile (/profile)")
        print("  ✅ Login History Tracking")
        print("  ✅ Blockchain Audit Trail")
        print("\nNext Steps:")
        print("  1. Install new dependencies: pip install -r requirements.txt")
        print("  2. Run app: python run.py")
        print("  3. Visit: http://localhost:5001/vault")
        print("=" * 70 + "\n")


if __name__ == '__main__':
    update_database()

