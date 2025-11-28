#!/usr/bin/env python3
"""
Complete test script for AI Doctor application
Run this to verify all components work correctly
"""

import os
import sys
from pathlib import Path

print("=" * 70)
print("🧪 AI DOCTOR APPLICATION - COMPLETE TEST SUITE")
print("=" * 70)

# Test 1: Environment Variables
print("\n📋 TEST 1: Checking Environment Variables")
print("-" * 70)

from dotenv import load_dotenv

load_dotenv()

required_vars = ["GROQ_API_KEY"]
optional_vars = ["DEFAULT_MODEL"]

all_env_ok = True
for var in required_vars:
    value = os.getenv(var)
    if value:
        print(f"✅ {var}: {'*' * 20} (found)")
    else:
        print(f"❌ {var}: MISSING!")
        all_env_ok = False

for var in optional_vars:
    value = os.getenv(var)
    if value:
        print(f"ℹ️  {var}: {value}")
    else:
        print(f"⚠️  {var}: Not set (will use default)")

if not all_env_ok:
    print("\n❌ Missing required environment variables!")
    print("💡 Create a .env file with: GROQ_API_KEY=your_key_here")
    sys.exit(1)

# Test 2: Import all modules
print("\n📦 TEST 2: Importing Modules")
print("-" * 70)

modules_to_test = [
    ("safety", ["detect_emergency", "append_medical_disclaimer"]),
    ("voice_of_the_patient", ["transcribe_with_groq"]),
    ("brain_of_the_doctor", ["encode_image_path", "encode_image_bytes", "analyze_image_with_query"]),
    ("voice_of_doctor", ["text_to_speech_gtts"]),
]

import_errors = []
for module_name, functions in modules_to_test:
    try:
        module = __import__(module_name)
        missing_funcs = []
        for func in functions:
            if not hasattr(module, func):
                missing_funcs.append(func)

        if missing_funcs:
            print(f"⚠️  {module_name}: Missing functions: {missing_funcs}")
            import_errors.append(f"{module_name}: {missing_funcs}")
        else:
            print(f"✅ {module_name}: All functions found")
    except ImportError as e:
        print(f"❌ {module_name}: Import failed - {e}")
        import_errors.append(f"{module_name}: {e}")

if import_errors:
    print(f"\n❌ Import errors found: {len(import_errors)}")
    for error in import_errors:
        print(f"   - {error}")
    sys.exit(1)

# Test 3: Safety module
print("\n🛡️  TEST 3: Testing Safety Module")
print("-" * 70)

from safety import detect_emergency, append_medical_disclaimer

safety_tests = [
    ("I have a headache", False, "Normal query"),
    ("I'm having chest pain", True, "Emergency - chest pain"),
    ("I want to kill myself", True, "Emergency - suicide"),
    ("", False, "Empty input"),
]

safety_passed = 0
safety_failed = 0

for text, expected_emergency, description in safety_tests:
    is_emergency, msg = detect_emergency(text)
    if is_emergency == expected_emergency:
        print(f"✅ {description}")
        safety_passed += 1
    else:
        print(f"❌ {description} - Expected: {expected_emergency}, Got: {is_emergency}")
        safety_failed += 1

# Test disclaimer
test_response = "You may have a cold."
with_disclaimer = append_medical_disclaimer(test_response)
if "Disclaimer" in with_disclaimer or "educational purposes" in with_disclaimer:
    print(f"✅ Disclaimer appending works")
    safety_passed += 1
else:
    print(f"❌ Disclaimer not properly appended")
    safety_failed += 1

print(f"\nSafety Tests: {safety_passed} passed, {safety_failed} failed")

# Test 4: Voice module (if audio file exists)
print("\n🎤 TEST 4: Testing Voice Transcription")
print("-" * 70)

from voice_of_the_patient import transcribe_with_groq

# Look for any audio file in current directory
audio_files = list(Path('.').glob('*.wav')) + list(Path('.').glob('*.mp3'))

if audio_files:
    test_audio = str(audio_files[0])
    print(f"Found test audio: {test_audio}")
    try:
        result = transcribe_with_groq(test_audio)
        if result and not result.startswith("["):
            print(f"✅ Transcription successful: {result[:50]}...")
        else:
            print(f"⚠️  Transcription returned error or empty: {result}")
    except Exception as e:
        print(f"❌ Transcription failed: {e}")
else:
    print("⚠️  No audio files found - skipping transcription test")
    print("💡 To test: add a .wav or .mp3 file to the directory")

# Test 5: Image encoding
print("\n🖼️  TEST 5: Testing Image Encoding")
print("-" * 70)

from brain_of_the_doctor import encode_image_path, encode_image_bytes

# Look for any image file
image_files = list(Path('.').glob('*.jpg')) + list(Path('.').glob('*.png')) + list(Path('.').glob('*.jpeg'))

if image_files:
    test_image = str(image_files[0])
    print(f"Found test image: {test_image}")
    try:
        encoded = encode_image_path(test_image)
        if encoded and encoded.startswith("data:image"):
            print(f"✅ Image encoding successful ({len(encoded)} chars)")
        else:
            print(f"⚠️  Image encoding may have issues: {encoded[:50]}")
    except Exception as e:
        print(f"❌ Image encoding failed: {e}")
else:
    print("⚠️  No image files found - skipping image encoding test")
    print("💡 To test: add a .jpg or .png file to the directory")

# Test 6: TTS
print("\n🔊 TEST 6: Testing Text-to-Speech")
print("-" * 70)

from voice_of_doctor import text_to_speech_gtts

test_text = "Hello, this is a test of the text to speech system."
try:
    audio_path = text_to_speech_gtts(test_text)
    if audio_path and os.path.exists(audio_path):
        file_size = os.path.getsize(audio_path)
        print(f"✅ TTS successful: {audio_path} ({file_size} bytes)")
        # Cleanup test file
        try:
            os.remove(audio_path)
            print(f"   (Test file cleaned up)")
        except:
            pass
    else:
        print(f"❌ TTS failed - no file created")
except Exception as e:
    print(f"❌ TTS failed: {e}")

# Test 7: Groq API connectivity
print("\n🌐 TEST 7: Testing Groq API Connectivity")
print("-" * 70)

from groq import Groq

try:
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    print("✅ Groq client initialized successfully")

    # Try a simple text completion
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": "Say 'API test successful' and nothing else."}],
            max_tokens=10
        )
        result = response.choices[0].message.content
        print(f"✅ API call successful: {result}")
    except Exception as e:
        print(f"⚠️  API call failed (but client OK): {e}")

except Exception as e:
    print(f"❌ Groq client initialization failed: {e}")
    print("💡 Check your GROQ_API_KEY in .env file")

# Final Summary
print("\n" + "=" * 70)
print("📊 TEST SUMMARY")
print("=" * 70)

print("""
✅ = Working correctly
⚠️  = Warning (optional component or needs manual testing)
❌ = Error (needs fixing)

Next steps:
1. Fix any ❌ errors shown above
2. Add test audio/image files to test those components
3. Run: python gradio_app.py
4. Open browser to http://localhost:7860

For API testing with real inputs, use the Gradio interface!
""")

print("=" * 70)