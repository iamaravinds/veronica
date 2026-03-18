#!/bin/bash

# Setup voice input for Veronica

echo "=========================================="
echo "  VOICE INPUT SETUP FOR OLLAMA TOOLS"
echo "=========================================="
echo ""

# Run from script directory (or project root)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found. Run ./setup.sh first."
    exit 1
fi

source venv/bin/activate

echo "Installing voice input dependencies..."
echo ""

# Install SpeechRecognition
echo "1. Installing SpeechRecognition..."
pip install SpeechRecognition

# Install PyAudio
echo ""
echo "2. Installing PyAudio..."

# Check OS - PyAudio needs system portaudio library first
if [[ "$OSTYPE" == "darwin"* ]]; then
    # macOS: portaudio MUST be installed before pip install pyaudio
    echo "Detected macOS"
    if ! brew list portaudio &>/dev/null; then
        echo "Installing portaudio via Homebrew (required for PyAudio)..."
        if command -v brew &> /dev/null; then
            brew install portaudio
        else
            echo "❌ Homebrew required. Install from https://brew.sh then run: brew install portaudio"
            exit 1
        fi
    else
        echo "✓ portaudio already installed"
    fi
    echo "Installing PyAudio..."
    pip install pyaudio
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    # Linux
    echo "Detected Linux"
    echo "Installing portaudio19-dev..."
    sudo apt-get update
    sudo apt-get install -y portaudio19-dev python3-pyaudio
    pip install pyaudio
else
    # Windows or other
    echo "Installing PyAudio..."
    pip install pyaudio
fi

echo ""
echo "=========================================="
echo "  TESTING VOICE INPUT"
echo "=========================================="
echo ""

# Test voice input
python3 << 'EOF'
try:
    import speech_recognition as sr
    import pyaudio
    
    print("✓ SpeechRecognition installed")
    print("✓ PyAudio installed")
    print("")
    
    # Test microphone
    try:
        mic = sr.Microphone()
        with mic as source:
            pass
        print("✓ Microphone detected and working")
        print("")
        print("========================================")
        print("  ✅ VOICE INPUT READY!")
        print("========================================")
        print("")
        print("Start chat with voice:")
        print("  python main_voice.py --voice")
        print("")
        print("Or use the shortcut:")
        print("  python main_voice.py -v")
        print("")
        print("During chat, type 'voice' or 'v' to speak")
        print("")
        
    except Exception as e:
        print(f"⚠️  Microphone test failed: {e}")
        print("")
        print("Voice input libraries are installed but microphone")
        print("may not be properly configured.")
        
except ImportError as e:
    print(f"❌ Installation incomplete: {e}")
    print("")
    print("Please install manually:")
    print("  pip install SpeechRecognition pyaudio")
EOF

echo "=========================================="
