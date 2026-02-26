"""Update database schema - add emotion column if missing"""
from app import create_app, db
import sqlite3

app = create_app()

with app.app_context():
    conn = sqlite3.connect('instance/site.db')
    cursor = conn.cursor()
    
    # Check if emotion column exists
    cursor.execute("PRAGMA table_info(login_history)")
    columns = [row[1] for row in cursor.fetchall()]
    
    if 'emotion' not in columns:
        print("Adding 'emotion' column to login_history table...")
        try:
            cursor.execute("ALTER TABLE login_history ADD COLUMN emotion VARCHAR(50)")
            conn.commit()
            print("✓ Successfully added 'emotion' column")
        except Exception as e:
            print(f"✗ Error adding column: {e}")
    else:
        print("✓ 'emotion' column already exists")
    
    # Verify all tables exist
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    required_tables = ['notification', 'announcement', 'attendance_log', 'chat_message', 'login_history']
    print("\nDatabase tables:")
    for table in required_tables:
        if table in tables:
            print(f"  ✓ {table}")
        else:
            print(f"  ✗ {table} - MISSING")
    
    conn.close()
    print("\n✓ Database schema update complete!")

