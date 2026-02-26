#!/usr/bin/env python
"""Quick setup verification script"""
import sqlite3
import os

print("=" * 60)
print("SETUP VERIFICATION")
print("=" * 60)

# Check database
db_path = 'instance/site.db'
if os.path.exists(db_path):
    print(f"\n✓ Database found: {db_path}")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    print(f"✓ Found {len(tables)} tables")
    
    # Check for new tables
    required_tables = ['notification', 'announcement', 'attendance_log', 'chat_message']
    print("\nNew tables check:")
    for table in required_tables:
        if table in tables:
            print(f"  ✓ {table}")
        else:
            print(f"  ✗ {table} - MISSING")
    
    # Check login_history emotion column
    try:
        cursor.execute("PRAGMA table_info(login_history)")
        columns = [row[1] for row in cursor.fetchall()]
        if 'emotion' in columns:
            print("\n✓ login_history table has 'emotion' column")
        else:
            print("\n✗ login_history table missing 'emotion' column")
    except:
        print("\n✗ Could not check login_history table")
    
    conn.close()
else:
    print(f"\n✗ Database not found: {db_path}")

# Check dependencies
print("\n" + "=" * 60)
print("DEPENDENCIES CHECK")
print("=" * 60)

try:
    import flask_socketio
    print(f"✓ Flask-SocketIO {flask_socketio.__version__}")
except ImportError:
    print("✗ Flask-SocketIO not installed")

try:
    import eventlet
    print(f"✓ eventlet installed")
except ImportError:
    print("✗ eventlet not installed")

try:
    import socketio
    print(f"✓ python-socketio {socketio.__version__}")
except ImportError:
    print("✗ python-socketio not installed")

try:
    from app import create_app
    app = create_app()
    print("✓ Flask app created successfully")
    
    # Check if new routes are registered
    with app.app_context():
        from flask import url_for
        routes = []
        try:
            url_for('notifications.view_notifications')
            routes.append('✓ notifications routes')
        except:
            routes.append('✗ notifications routes')
        
        try:
            url_for('announcements.view_announcements')
            routes.append('✓ announcements routes')
        except:
            routes.append('✗ announcements routes')
        
        try:
            url_for('chat.chat_home')
            routes.append('✓ chat routes')
        except:
            routes.append('✗ chat routes')
        
        try:
            url_for('report.download_report')
            routes.append('✓ report routes')
        except:
            routes.append('✗ report routes')
        
        print("\nRoute registration:")
        for route in routes:
            print(f"  {route}")
            
except Exception as e:
    print(f"✗ Error creating app: {e}")

print("\n" + "=" * 60)
print("SETUP COMPLETE!")
print("=" * 60)
print("\nTo start the server, run: python run.py")
print("Then visit: http://localhost:5001")

