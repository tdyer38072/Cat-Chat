#!/usr/bin/env python3
"""
CAT CHAT Environment Verification Script (Launcher Version)
Tests .env loading and API key availability without user input
"""

# Load environment variables first
from dotenv import load_dotenv
load_dotenv()

import os
import sys

def check_environment_silent():
    """Check if environment variables are loading correctly (silent mode for launcher)"""
    
    success = True
    
    # Check if .env file exists
    env_file_path = os.path.join(os.path.dirname(__file__), '.env')
    if not os.path.exists(env_file_path):
        print("❌ .env file not found")
        return False
    
    print("✅ .env file found")
    
    # Check critical API keys
    keys_to_check = [
        ('OPENAI_API_KEY', 'OpenAI'),
        ('CLAUDE_API_KEY', 'Claude'), 
        ('ACCESS_TOKENS', 'CAT CHAT Pro')
    ]
    
    found_keys = 0
    
    for key, description in keys_to_check:
        value = os.getenv(key)
        if value and value.strip():
            masked_value = value[:6] + "..." + value[-4:] if len(value) > 10 else "***"
            print(f"✅ {description}: {masked_value}")
            found_keys += 1
        else:
            print(f"❌ {description}: Missing")
            success = False
    
    # Quick module test
    try:
        from flask import Flask
        print("✅ Flask available")
    except ImportError:
        print("❌ Flask missing")
        success = False
    
    try:
        import openai
        print("✅ OpenAI library available")
    except ImportError:
        print("❌ OpenAI library missing")
    
    return success and found_keys >= 1

if __name__ == "__main__":
    # Check if running from launcher (no interactive mode)
    if len(sys.argv) > 1 and sys.argv[1] == "--launcher":
        success = check_environment_silent()
        sys.exit(0 if success else 1)
    else:
        # Full interactive mode
        from verify_environment import check_environment
        check_environment()
