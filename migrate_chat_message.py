"""
Database Migration Script for ChatMessage
Adds is_deleted, is_edited, and edited_at columns to chat_message table
"""

from app import create_app, db
from sqlalchemy import text, inspect
import sys

def migrate_chat_message():
    """
    Add new columns to chat_message table for edit/delete functionality
    """
    app = create_app()
    
    with app.app_context():
        print("=" * 60)
        print("ChatMessage Table Migration")
        print("=" * 60)
        print("\n📝 Adding new columns to chat_message table...")
        
        try:
            # Check if table exists first
            inspector = inspect(db.engine)
            if 'chat_message' not in inspector.get_table_names():
                print("❌ Table 'chat_message' does not exist!")
                print("   Please run the app first to create the table.")
                return False
            
            # Check if columns already exist
            columns = [col['name'] for col in inspector.get_columns('chat_message')]
            print(f"\n📋 Existing columns: {', '.join(columns)}")
            
            columns_to_add = []
            
            if 'is_deleted' not in columns:
                columns_to_add.append(('is_deleted', 'BOOLEAN DEFAULT 0'))
            else:
                print("✅ Column 'is_deleted' already exists")
            
            if 'is_edited' not in columns:
                columns_to_add.append(('is_edited', 'BOOLEAN DEFAULT 0'))
            else:
                print("✅ Column 'is_edited' already exists")
            
            if 'edited_at' not in columns:
                columns_to_add.append(('edited_at', 'DATETIME'))
            else:
                print("✅ Column 'edited_at' already exists")
            
            if not columns_to_add:
                print("\n✅ All columns already exist! Migration not needed.")
                return True
            
            # Add missing columns
            for col_name, col_type in columns_to_add:
                try:
                    db.session.execute(text(f"""
                        ALTER TABLE chat_message 
                        ADD COLUMN {col_name} {col_type}
                    """))
                    print(f"✅ Added column: {col_name}")
                except Exception as e:
                    if "duplicate column name" in str(e).lower() or "already exists" in str(e).lower():
                        print(f"⏭️  Column {col_name} already exists")
                    else:
                        print(f"❌ Error adding column {col_name}: {e}")
                        raise
            
            # Commit changes
            db.session.commit()
            
            print("\n" + "=" * 60)
            print("✅ Migration completed successfully!")
            print("=" * 60)
            print("\n📋 New columns added:")
            for col_name, _ in columns_to_add:
                print(f"   • {col_name}")
            print("\n✅ You can now use edit/delete features in chat!")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"\n❌ Migration failed: {e}")
            print("\nPlease check the error above and try again.")
            return False

if __name__ == '__main__':
    try:
        success = migrate_chat_message()
        if success:
            print("\n✅ Migration script completed!")
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Script error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

