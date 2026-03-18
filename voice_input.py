#!/usr/bin/env python3
"""
Voice Input Module for Veronica
Supports speech-to-text using system microphone
"""

import os
import sys

def check_voice_libraries():
    """Check which voice libraries are available."""
    available = []
    
    # Check for SpeechRecognition
    try:
        import speech_recognition as sr
        available.append('speech_recognition')
    except ImportError:
        pass
    
    # Check for pyaudio
    try:
        import pyaudio
        available.append('pyaudio')
    except ImportError:
        pass
    
    return available

def get_voice_input(timeout=15, phrase_time_limit=45):
    """
    Capture voice input from microphone and convert to text.
    
    Args:
        timeout: Seconds to wait for speech to start
        phrase_time_limit: Maximum seconds for phrase (how long you can speak)
        
    Returns:
        str: Transcribed text or None if failed
    """
    try:
        import speech_recognition as sr
    except ImportError:
        print("\n❌ Voice input requires speech_recognition library")
        print("Install with: pip install SpeechRecognition pyaudio")
        return None
    
    recognizer = sr.Recognizer()
    # Wait longer for pauses so brief hesitations don't cut you off (default 0.8s)
    recognizer.pause_threshold = 1.5
    
    try:
        with sr.Microphone() as source:
            print(f"\n🎤 Listening... (speak now, up to {phrase_time_limit}s — pause when done)")
            
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # Listen for audio
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )
            
            print("🔄 Processing speech...")
            
            # Convert speech to text using Google Speech Recognition
            text = recognizer.recognize_google(audio)
            
            return text
            
    except sr.WaitTimeoutError:
        print("⏱️  No speech detected (timeout)")
        return None
    except sr.UnknownValueError:
        print("❌ Could not understand audio")
        return None
    except sr.RequestError as e:
        print(f"❌ Speech recognition error: {e}")
        return None
    except OSError as e:
        if "No Default Input" in str(e):
            print("❌ No microphone detected")
        else:
            print(f"❌ Microphone error: {e}")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def get_voice_input_offline(timeout=15, phrase_time_limit=45):
    """
    Capture voice input using offline recognition (Sphinx).
    Requires pocketsphinx library.
    
    Args:
        timeout: Seconds to wait for speech to start
        phrase_time_limit: Maximum seconds for phrase
        
    Returns:
        str: Transcribed text or None if failed
    """
    try:
        import speech_recognition as sr
    except ImportError:
        print("❌ Voice input requires speech_recognition library")
        return None
    
    recognizer = sr.Recognizer()
    
    try:
        with sr.Microphone() as source:
            print("\n🎤 Listening (offline mode)... (speak now)")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )
            
            print("🔄 Processing speech (offline)...")
            
            # Use Sphinx for offline recognition
            text = recognizer.recognize_sphinx(audio)
            return text
            
    except sr.RequestError:
        print("❌ Sphinx not installed. Install with: pip install pocketsphinx")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

def test_microphone():
    """Test if microphone is working."""
    try:
        import speech_recognition as sr
    except ImportError:
        return False, "speech_recognition not installed"
    
    try:
        # Try to initialize microphone
        mic = sr.Microphone()
        with mic as source:
            pass
        return True, "Microphone is working"
    except OSError as e:
        return False, str(e)
    except Exception as e:
        return False, str(e)

# Tool definitions for Ollama (if you want the AI to control voice input)
TOOLS = [
    {
        'type': 'function',
        'function': {
            'name': 'get_voice_input',
            'description': 'Capture voice input from microphone and convert to text. Use when user wants to speak instead of type.',
            'parameters': {
                'type': 'object',
                'properties': {
                    'timeout': {
                        'type': 'integer',
                        'description': 'Seconds to wait for speech to start',
                        'default': 15
                    },
                    'phrase_time_limit': {
                        'type': 'integer',
                        'description': 'Maximum seconds for the phrase (how long user can speak)',
                        'default': 45
                    }
                },
                'required': []
            }
        }
    }
]

if __name__ == '__main__':
    # Test voice input
    print("Testing voice input...")
    print("=" * 60)
    
    # Check libraries
    available = check_voice_libraries()
    print(f"Available libraries: {', '.join(available) if available else 'None'}")
    
    if 'speech_recognition' not in available:
        print("\n⚠️  speech_recognition not installed")
        print("Install with: pip install SpeechRecognition pyaudio")
        sys.exit(1)
    
    # Test microphone
    working, message = test_microphone()
    print(f"\nMicrophone test: {'✓' if working else '✗'} {message}")
    
    if working:
        print("\nTry speaking now...")
        text = get_voice_input()
        
        if text:
            print(f"\n✓ You said: \"{text}\"")
        else:
            print("\n✗ No speech captured")
