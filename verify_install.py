#!/usr/bin/env python
"""Verify all required modules are installed"""
import sys

modules_to_check = {
    'reportlab': 'PDF report generation',
    'eventlet': 'SocketIO async support',
    'pandas': 'Data analytics',
    'plotly': 'Charts and graphs',
    'openpyxl': 'Excel export',
    'cryptography': 'Encryption',
    'flask_socketio': 'Real-time chat'
}

print("=" * 70)
print("MODULE INSTALLATION CHECK")
print("=" * 70)

missing = []
installed = []

for module, description in modules_to_check.items():
    try:
        if module == 'flask_socketio':
            import flask_socketio
            print(f"✓ {module:20} - {description}")
            installed.append(module)
        else:
            __import__(module)
            print(f"✓ {module:20} - {description}")
            installed.append(module)
    except ImportError:
        print(f"✗ {module:20} - {description} - MISSING")
        missing.append(module)

print("=" * 70)
print(f"\nSummary: {len(installed)}/{len(modules_to_check)} modules installed")

if missing:
    print(f"\n❌ MISSING MODULES ({len(missing)}):")
    for m in missing:
        print(f"   - {m}")
    print("\nTo install missing modules, run:")
    print(f"   pip install {' '.join(missing)}")
    sys.exit(1)
else:
    print("\n✅ ALL MODULES INSTALLED!")
    sys.exit(0)

