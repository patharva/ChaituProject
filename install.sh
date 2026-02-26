#!/bin/bash

echo "🚀 SecureUploader Installation Script for macOS/Linux"
echo "====================================================="

echo ""
echo "📋 Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

python3 --version

echo ""
echo "📦 Installing dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo ""
    echo "⚠️  Some packages failed to install. Trying alternative approach..."
    echo ""
    pip3 install Flask==3.0.1
    pip3 install Flask-Bcrypt==1.0.1
    pip3 install flask-cors==5.0.1
    pip3 install Flask-JWT-Extended==4.7.1
    pip3 install Flask-Login==0.6.3
    pip3 install Flask-SocketIO==5.5.1
    pip3 install Flask-SQLAlchemy==3.1.1
    pip3 install gunicorn
    pip3 install Pillow==11.3.0
    pip3 install numpy==1.24.3
    pip3 install Werkzeug==3.0.1
    pip3 install opencv-python==4.12.0.88
    pip3 install tensorflow==2.16.1
    pip3 install mtcnn==1.0.0
fi

echo ""
echo "🗄️  Setting up database..."
python3 -c "from app import create_app, db; app = create_app(); app.app_context().push(); db.create_all(); print('Database created successfully!')"

echo ""
echo "🎉 Installation completed!"
echo ""
echo "📋 Next steps:"
echo "1. Run: python3 run.py"
echo "2. Open browser: http://localhost:5001"
echo "3. Register with face authentication"
echo ""
