#!/bin/bash

# Setup script for Veronica

echo "🚀 Setting up Veronica..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Create data directory
echo "📁 Creating data directory..."
mkdir -p data documents

# Copy environment file
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your API keys and settings"
fi

# Make main.py executable
chmod +x main.py

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env file with your API keys:"
echo "     - Get NewsAPI key: https://newsapi.org/"
echo "     - Get OpenWeather key: https://openweathermap.org/api"
echo "  2. Activate virtual environment: source venv/bin/activate"
echo "  3. Run: python main.py"
echo ""
echo "Optional configurations:"
echo "  - Set up PostgreSQL credentials in .env for database tools"
echo "  - Add RSS feed URLs in .env"
echo "  - Configure email credentials for email reader (if needed)"
echo ""
