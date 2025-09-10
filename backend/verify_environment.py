#!/usr/bin/env python3
"""
CAT CHAT Environment Verification Script
Tests .env loading and API key availability
"""

# Load environment variables first
from dotenv import load_dotenv
load_dotenv()

import os

def check_environment():
    """Check if environment variables are loading correctly"""
    
    print("🔧 CAT CHAT Environment Verification")
    print("=" * 50)
    print()
    
    # Check if .env file exists
    env_file_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_file_path):
        print("✅ .env file found")
    else:
        print("❌ .env file not found")
        return False
    
    print()
    print("🔑 API Keys Status:")
    print("-" * 25)
    
    # Check critical API keys
    keys_to_check = [
        ('OPENAI_API_KEY', 'OpenAI'),
        ('CLAUDE_API_KEY', 'Claude'),
        ('ACCESS_TOKENS', 'CAT CHAT Pro'),
        ('MAKE_WEBHOOK_URL', 'Make.com Webhook'),
        ('GITHUB_TOKEN', 'GitHub'),
        ('DRIVE_ROOT_ID', 'Google Drive')
    ]
    
    found_keys = 0
    total_keys = len(keys_to_check)
    
    for key, description in keys_to_check:
        value = os.getenv(key)
        if value and value.strip():
            # Mask the key for security
            masked_value = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
            print(f"✅ {description:<20} : {masked_value}")
            found_keys += 1
        else:
            print(f"❌ {description:<20} : Not found")
    
    print()
    print("📊 Summary:")
    print(f"   Found: {found_keys}/{total_keys} API keys")
    print(f"   Status: {'✅ Good to go!' if found_keys >= 2 else '⚠️ Missing critical keys'}")
    
    print()
    print("🚀 Quick Test:")
    
    # Test importing key modules
    try:
        from flask import Flask
        print("✅ Flask import successful")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ python-dotenv import successful")
    except ImportError as e:
        print(f"❌ python-dotenv import failed: {e}")
        return False
    
    try:
        import openai
        print("✅ OpenAI import successful")
    except ImportError as e:
        print(f"❌ OpenAI import failed: {e}")
    
    print()
    
    if found_keys >= 1:
        print("🎯 Environment Ready!")
        print()
        print("Next steps:")
        print("1. Run: python app_production.py")
        print("2. Run: python app_simple.py (for testing)")
        print("3. Start frontend: cd ../frontend && npm run dev")
        return True
    else:
        print("⚠️ Environment Issues Found!")
        print()
        print("Please check your .env file and ensure API keys are set.")
        return False

if __name__ == "__main__":
    success = check_environment()
    
    if success:
        print()
        print("🔥 CAT CHAT is ready to launch! 🐱")
    else:
        print()
        print("🔧 Please fix the issues above before launching CAT CHAT")
        
    input("\nPress Enter to exit...")
