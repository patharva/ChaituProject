#!/usr/bin/env python3
"""
SecureUploader Installation Script
This script helps install all required dependencies for the SecureUploader project.
"""

import subprocess
import sys
import os

def run_command(command):
    """Run a command and return the result."""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, e.stderr

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Error: Python 3.8 or higher is required.")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible.")
    return True

def install_requirements():
    """Install requirements from requirements.txt."""
    print("📦 Installing dependencies from requirements.txt...")
    
    # Try to install all requirements at once
    success, output = run_command("pip install -r requirements.txt")
    
    if success:
        print("✅ All dependencies installed successfully!")
        return True
    else:
        print("⚠️  Some dependencies failed to install. Trying individual installation...")
        
        # Individual package installation
        packages = [
            "Flask==3.0.1",
            "Flask-Bcrypt==1.0.1", 
            "flask-cors==5.0.1",
            "Flask-JWT-Extended==4.7.1",
            "Flask-Login==0.6.3",
            "Flask-SocketIO==5.5.1",
            "Flask-SQLAlchemy==3.1.1",
            "gunicorn",
            "Pillow==11.3.0",
            "numpy==1.24.3",
            "Werkzeug==3.0.1"
        ]
        
        failed_packages = []
        
        for package in packages:
            print(f"Installing {package}...")
            success, output = run_command(f"pip install {package}")
            if not success:
                failed_packages.append(package)
                print(f"❌ Failed to install {package}")
            else:
                print(f"✅ Successfully installed {package}")
        
        # Try to install problematic packages with alternatives
        print("\n🔧 Trying alternative installations for problematic packages...")
        
        # OpenCV
        success, _ = run_command("pip install opencv-python==4.12.0.88")
        if not success:
            success, _ = run_command("pip install opencv-python-headless==4.12.0.88")
        if success:
            print("✅ OpenCV installed successfully")
        else:
            failed_packages.append("opencv-python")
        
        # TensorFlow
        success, _ = run_command("pip install tensorflow==2.16.1")
        if not success:
            success, _ = run_command("pip install tensorflow-cpu==2.16.1")
        if success:
            print("✅ TensorFlow installed successfully")
        else:
            failed_packages.append("tensorflow")
        
        # MTCNN
        success, _ = run_command("pip install mtcnn==1.0.0")
        if success:
            print("✅ MTCNN installed successfully")
        else:
            failed_packages.append("mtcnn")
        
        if failed_packages:
            print(f"\n❌ Failed to install: {', '.join(failed_packages)}")
            print("Please install these packages manually:")
            for package in failed_packages:
                print(f"  pip install {package}")
            return False
        else:
            print("✅ All dependencies installed successfully!")
            return True

def create_database():
    """Create the database if it doesn't exist."""
    print("🗄️  Setting up database...")
    try:
        from app import create_app, db
        app = create_app()
        with app.app_context():
            db.create_all()
        print("✅ Database created successfully!")
        return True
    except Exception as e:
        print(f"❌ Database creation failed: {e}")
        return False

def main():
    """Main installation function."""
    print("🚀 SecureUploader Installation Script")
    print("=" * 40)
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Install requirements
    if not install_requirements():
        print("\n❌ Installation failed. Please check the error messages above.")
        sys.exit(1)
    
    # Create database
    if not create_database():
        print("\n⚠️  Database creation failed, but you can still run the application.")
        print("The database will be created automatically when you first run the app.")
    
    print("\n🎉 Installation completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run the application: python run.py")
    print("2. Open your browser: http://localhost:5001")
    print("3. Register a new account with face authentication")
    print("4. Start using SecureUploader!")
    
    print("\n📚 For more help, check SETUP_GUIDE.md")

if __name__ == "__main__":
    main()
