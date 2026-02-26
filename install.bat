@echo off
echo 🚀 SecureUploader Installation Script for Windows
echo ================================================

echo.
echo 📋 Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo.
echo 📦 Installing dependencies...
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo.
    echo ⚠️  Some packages failed to install. Trying alternative approach...
    echo.
    pip install Flask==3.0.1
    pip install Flask-Bcrypt==1.0.1
    pip install flask-cors==5.0.1
    pip install Flask-JWT-Extended==4.7.1
    pip install Flask-Login==0.6.3
    pip install Flask-SocketIO==5.5.1
    pip install Flask-SQLAlchemy==3.1.1
    pip install gunicorn
    pip install Pillow==11.3.0
    pip install numpy==1.24.3
    pip install Werkzeug==3.0.1
    pip install opencv-python==4.12.0.88
    pip install tensorflow==2.16.1
    pip install mtcnn==1.0.0
)

echo.
echo 🗄️  Setting up database...
python -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all(); print('Database created successfully!')"

echo.
echo 🎉 Installation completed!
echo.
echo 📋 Next steps:
echo 1. Run: python run.py
echo 2. Open browser: http://localhost:5001
echo 3. Register with face authentication
echo.
pause
