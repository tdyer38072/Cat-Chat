#!/usr/bin/env python3
"""
CAT CHAT Connection Diagnostic and Repair Tool
Purpose: Diagnose and fix connection issues automatically
"""

import os
import sys
import subprocess
import logging
import json
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def check_python_version():
    """Check Python version compatibility"""
    version = sys.version_info
    logger.info(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        logger.error("Python 3.8+ required. Current version is incompatible.")
        return False
    
    logger.info("✅ Python version is compatible")
    return True

def check_and_install_dependencies():
    """Check and install missing dependencies"""
    logger.info("Checking dependencies...")
    
    # Core dependencies
    required_packages = [
        'flask',
        'flask-cors', 
        'python-dotenv',
        'requests',
        'psutil',
        'openai',
        'numpy'
    ]
    
    # Optional dependencies
    optional_packages = [
        'sentence-transformers',
        'cryptography',
        'flask-socketio'
    ]
    
    missing_core = []
    missing_optional = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            logger.info(f"✅ {package} available")
        except ImportError:
            missing_core.append(package)
            logger.warning(f"❌ {package} missing")
    
    for package in optional_packages:
        try:
            __import__(package.replace('-', '_'))
            logger.info(f"✅ {package} available")
        except ImportError:
            missing_optional.append(package)
            logger.info(f"⚠️ {package} missing (optional)")
    
    # Install missing core packages
    if missing_core:
        logger.info(f"Installing missing core packages: {missing_core}")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_core)
            logger.info("✅ Core packages installed")
        except subprocess.CalledProcessError as e:
            logger.error(f"❌ Failed to install core packages: {e}")
            return False
    
    # Install optional packages (non-critical)
    if missing_optional:
        logger.info(f"Installing optional packages: {missing_optional}")
        for package in missing_optional:
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
                logger.info(f"✅ {package} installed")
            except subprocess.CalledProcessError:
                logger.warning(f"⚠️ Failed to install {package} (continuing without it)")
    
    return True

def check_environment_variables():
    """Check required environment variables"""
    logger.info("Checking environment variables...")
    
    env_file = Path('.env')
    if not env_file.exists():
        logger.error("❌ .env file not found")
        return False
    
    # Load environment
    try:
        from dotenv import load_dotenv
        load_dotenv()
        logger.info("✅ .env file loaded")
    except Exception as e:
        logger.error(f"❌ Failed to load .env: {e}")
        return False
    
    # Check API keys
    openai_key = os.getenv('OPENAI_API_KEY')
    claude_key = os.getenv('CLAUDE_API_KEY')
    
    if not openai_key and not claude_key:
        logger.error("❌ No AI API keys found. Set OPENAI_API_KEY or CLAUDE_API_KEY")
        return False
    
    if openai_key:
        logger.info("✅ OpenAI API key found")
    if claude_key:
        logger.info("✅ Claude API key found")
    
    return True

def check_file_structure():
    """Check required file structure"""
    logger.info("Checking file structure...")
    
    required_files = [
        'app_production.py',
        'start_production.py',
        'services/ai_service.py',
        'services/memory_service.py',
        'enhanced_memory_manager.py',
        'api/health_routes.py',
        'api/chat_routes.py'
    ]
    
    missing_files = []
    for file_path in required_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
        else:
            logger.info(f"✅ {file_path}")
    
    if missing_files:
        logger.error(f"❌ Missing files: {missing_files}")
        return False
    
    logger.info("✅ All required files present")
    return True

def check_directories():
    """Check and create required directories"""
    logger.info("Checking directories...")
    
    required_dirs = ['data', 'logs', 'output']
    
    for directory in required_dirs:
        dir_path = Path(directory)
        if not dir_path.exists():
            logger.info(f"Creating directory: {directory}")
            dir_path.mkdir(exist_ok=True)
        logger.info(f"✅ {directory}")
    
    return True

def test_basic_imports():
    """Test basic imports that are required for startup"""
    logger.info("Testing basic imports...")
    
    try:
        import flask
        logger.info("✅ Flask import successful")
        
        from flask import Flask, jsonify
        logger.info("✅ Flask components import successful")
        
        from services.ai_service import get_ai_service
        logger.info("✅ AI service import successful")
        
        from services.memory_service import get_memory_service
        logger.info("✅ Memory service import successful")
        
        return True
        
    except ImportError as e:
        logger.error(f"❌ Import failed: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Unexpected error during imports: {e}")
        return False

def test_ai_service():
    """Test AI service initialization"""
    logger.info("Testing AI service...")
    
    try:
        from services.ai_service import get_ai_service
        ai_service = get_ai_service()
        
        if ai_service:
            status = ai_service.get_service_status()
            logger.info(f"✅ AI service initialized: {status.get('primary_service', 'unknown')}")
            return True
        else:
            logger.error("❌ AI service failed to initialize")
            return False
            
    except Exception as e:
        logger.error(f"❌ AI service test failed: {e}")
        return False

def test_memory_service():
    """Test memory service initialization"""
    logger.info("Testing memory service...")
    
    try:
        from services.memory_service import get_memory_service
        memory_service = get_memory_service()
        
        if memory_service:
            stats = memory_service.get_comprehensive_stats()
            logger.info("✅ Memory service initialized")
            return True
        else:
            logger.error("❌ Memory service failed to initialize")
            return False
            
    except Exception as e:
        logger.error(f"❌ Memory service test failed: {e}")
        return False

def test_flask_app():
    """Test Flask app creation"""
    logger.info("Testing Flask app creation...")
    
    try:
        from app_production import create_app
        app = create_app()
        
        if app:
            logger.info("✅ Flask app created successfully")
            return True
        else:
            logger.error("❌ Flask app creation failed")
            return False
            
    except Exception as e:
        logger.error(f"❌ Flask app test failed: {e}")
        return False

def run_diagnostics():
    """Run complete diagnostic suite"""
    logger.info("=" * 60)
    logger.info("CAT CHAT CONNECTION DIAGNOSTIC STARTING")
    logger.info("=" * 60)
    
    tests = [
        ("Python Version", check_python_version),
        ("Dependencies", check_and_install_dependencies),
        ("Environment Variables", check_environment_variables),
        ("File Structure", check_file_structure),
        ("Directories", check_directories),
        ("Basic Imports", test_basic_imports),
        ("AI Service", test_ai_service),
        ("Memory Service", test_memory_service),
        ("Flask App", test_flask_app)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        logger.info(f"\n--- {test_name} ---")
        try:
            result = test_func()
            results[test_name] = result
            if result:
                logger.info(f"✅ {test_name} PASSED")
            else:
                logger.error(f"❌ {test_name} FAILED")
        except Exception as e:
            logger.error(f"❌ {test_name} ERROR: {e}")
            results[test_name] = False
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("DIAGNOSTIC SUMMARY")
    logger.info("=" * 60)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        logger.info(f"{test_name:<20} {status}")
    
    logger.info(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        logger.info("🎉 ALL TESTS PASSED - CAT CHAT should work properly!")
        logger.info("Run the ULTIMATE_CAT_CHAT_LAUNCHER.bat to start the system")
        return True
    else:
        logger.error("❌ Some tests failed. Please review the errors above.")
        return False

if __name__ == "__main__":
    success = run_diagnostics()
    
    if success:
        print("\n" + "=" * 60)
        print("✅ DIAGNOSTICS COMPLETE - SYSTEM READY")
        print("Run ULTIMATE_CAT_CHAT_LAUNCHER.bat to start CAT CHAT")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("❌ DIAGNOSTICS FAILED - ISSUES NEED RESOLUTION")
        print("Please fix the errors above before starting CAT CHAT")
        print("=" * 60)
    
    input("\nPress Enter to exit...")
