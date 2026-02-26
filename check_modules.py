#!/usr/bin/env python
"""Check and install missing modules"""
import subprocess
import sys

required_modules = {
    'reportlab': '4.0.7',
    'eventlet': '0.33.3',
    'pandas': '2.1.4',
    'plotly': '5.18.0',
    'openpyxl': '3.1.2',
    'cryptography': '41.0.7',
    'flask_socketio': '5.5.1'
}

print("=" * 60)
print("CHECKING MODULES")
print("=" * 60)

missing = []
installed = []

for module, version in required_modules.items():
    try:
        if module == 'flask_socketio':
            import flask_socketio
            print(f"✓ {module} (installed)")
            installed.append(module)
        else:
            __import__(module)
            print(f"✓ {module} (installed)")
            installed.append(module)
    except ImportError:
        print(f"✗ {module} (MISSING)")
        missing.append(module)

print("\n" + "=" * 60)
if missing:
    print(f"INSTALLING {len(missing)} MISSING MODULES...")
    print("=" * 60)
    for module in missing:
        version = required_modules[module]
        print(f"Installing {module}=={version}...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', f'{module}=={version}'])
    print("\n✓ Installation complete!")
else:
    print("✓ ALL MODULES INSTALLED!")
    print("=" * 60)

print("\nFINAL VERIFICATION:")
for module in required_modules.keys():
    try:
        if module == 'flask_socketio':
            import flask_socketio
        else:
            __import__(module)
        print(f"✓ {module}")
    except ImportError as e:
        print(f"✗ {module} - {e}")

