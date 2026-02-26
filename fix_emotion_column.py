"""Fix database - add emotion column to login_history"""
import sqlite3
import os

db_path = 'instance/site.db'

if not os.path.exists(db_path):
    print(f"❌ Database not found: {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check current columns
cursor.execute("PRAGMA table_info(login_history)")
cols = [row[1] for row in cursor.fetchall()]
print(f"Current columns: {cols}")

if 'emotion' not in cols:
    print("Adding emotion column...")
    try:
        cursor.execute("ALTER TABLE login_history ADD COLUMN emotion VARCHAR(50)")
        conn.commit()
        print("✓ emotion column added successfully!")
    except Exception as e:
        print(f"❌ Error: {e}")
else:
    print("✓ emotion column already exists")

# Verify
cursor.execute("PRAGMA table_info(login_history)")
cols = [row[1] for row in cursor.fetchall()]
print(f"Updated columns: {cols}")

conn.close()
print("\n✓ Database fix complete!")

