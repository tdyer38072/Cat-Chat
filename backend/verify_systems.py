#!/usr/bin/env python3
"""
CAT CHAT System Verification Suite
Complete verification of vector memory and theme systems
"""

import os
import sys
import subprocess
import logging
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking Dependencies")
    print("-" * 40)
    
    required_packages = [
        ('flask', 'Flask web framework'),
        ('numpy', 'Numerical computing'),
        ('psutil', 'System monitoring'),
    ]
    
    optional_packages = [
        ('sentence_transformers', 'Vector embeddings'),
    ]
    
    missing_required = []
    missing_optional = []
    
    # Check required packages
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"   ✅ {package} - {description}")
        except ImportError:
            missing_required.append(package)
            print(f"   ❌ {package} - {description}")
    
    # Check optional packages
    for package, description in optional_packages:
        try:
            __import__(package)
            print(f"   ✅ {package} - {description} (OPTIONAL)")
        except ImportError:
            missing_optional.append(package)
            print(f"   ⚠️  {package} - {description} (OPTIONAL)")
    
    if missing_required:
        print(f"\n❌ Missing required packages: {', '.join(missing_required)}")
        print(f"Install with: pip install {' '.join(missing_required)}")
        return False, missing_optional
    
    if missing_optional:
        print(f"\n⚠️  Missing optional packages: {', '.join(missing_optional)}")
        print(f"For full functionality: pip install {' '.join(missing_optional)}")
    
    print(f"\n✅ Dependencies check completed")
    return True, missing_optional

def run_vector_memory_test():
    """Run vector memory system test"""
    print(f"\n🧠 Running Vector Memory Test")
    print("=" * 50)
    
    try:
        # Import and run the test
        from test_vector_memory import test_vector_memory, test_enhanced_memory_manager
        
        vector_result = test_vector_memory()
        manager_result = test_enhanced_memory_manager()
        
        return vector_result and manager_result
        
    except ImportError as e:
        logger.error(f"❌ Could not import vector memory test: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Vector memory test failed: {e}")
        return False

def run_theme_system_test():
    """Run theme system test"""
    print(f"\n🎨 Running Theme System Test")
    print("=" * 50)
    
    try:
        # Import and run the test
        from test_theme_system import (
            test_theme_loading, test_theme_categories,
            test_theme_api_integration, test_theme_persona_mapping,
            generate_theme_summary
        )
        
        tests = [
            test_theme_loading(),
            test_theme_categories(), 
            test_theme_api_integration(),
            test_theme_persona_mapping()
        ]
        
        generate_theme_summary()
        
        return all(tests)
        
    except ImportError as e:
        logger.error(f"❌ Could not import theme system test: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Theme system test failed: {e}")
        return False

def test_production_startup():
    """Test if production system can start"""
    print(f"\n🚀 Testing Production Startup")
    print("-" * 40)
    
    try:
        # Check if startup files exist
        startup_file = Path("start_production.py")
        app_file = Path("app_production.py")
        
        if not startup_file.exists():
            logger.error("❌ start_production.py not found")
            return False
        
        if not app_file.exists():
            logger.error("❌ app_production.py not found")
            return False
        
        # Try importing the production app
        from app_production import create_app
        app = create_app()
        
        logger.info("✅ Production app can be created")
        
        # Test app configuration
        with app.app_context():
            enhanced_memory = app.config.get('ENHANCED_MEMORY')
            ai_service = app.config.get('AI_SERVICE')
            
            print(f"   Enhanced Memory: {'✅ Available' if enhanced_memory else '⚠️  Fallback mode'}")
            print(f"   AI Service: {'✅ Available' if ai_service else '⚠️  Not configured'}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Production startup test failed: {e}")
        return False

def main():
    """Main verification function"""
    print("🧪 CAT CHAT System Verification Suite")
    print("=" * 60)
    print("Testing: Vector Memory, Theme System, Production Readiness")
    print("=" * 60)
    
    # Change to backend directory if needed
    if not Path("app_production.py").exists():
        backend_path = Path("backend")
        if backend_path.exists():
            os.chdir(backend_path)
            print(f"📂 Changed to backend directory")
    
    # Check dependencies
    deps_ok, missing_optional = check_dependencies()
    
    # Run tests
    results = {}
    
    # Test production startup first
    results['production'] = test_production_startup()
    
    if deps_ok:
        # Run vector memory test
        results['vector_memory'] = run_vector_memory_test()
        
        # Run theme system test  
        results['theme_system'] = run_theme_system_test()
    else:
        print(f"\n⚠️  Skipping advanced tests due to missing dependencies")
        results['vector_memory'] = False
        results['theme_system'] = False
    
    # Generate final report
    print(f"\n" + "=" * 60)
    print(f"🎯 CAT CHAT SYSTEM VERIFICATION REPORT")
    print(f"=" * 60)
    
    print(f"📊 Test Results:")
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {test_name.replace('_', ' ').title()}: {status}")
    
    # Overall assessment
    passed = sum(results.values())
    total = len(results)
    
    print(f"\n🎲 Overall Score: {passed}/{total}")
    
    if passed == total:
        print(f"🎉 EXCELLENT! All systems verified and ready for production")
        print(f"   ✅ Production architecture: Working")
        print(f"   ✅ Vector memory system: {'Advanced' if not missing_optional else 'Basic'}")
        print(f"   ✅ Theme system: 70+ themes ready")
        print(f"   🚀 Ready for your MODEL_AUTOPILOT and SAFE_BRAIN_PROTOCOL integrations!")
    elif passed >= 2:
        print(f"✅ GOOD! Core systems working, some advanced features need attention")
        print(f"   Install missing dependencies for full functionality:")
        if missing_optional:
            print(f"   pip install {' '.join(missing_optional)}")
    else:
        print(f"⚠️  NEEDS ATTENTION! Core systems have issues")
        print(f"   Check error messages above and fix dependency issues")
    
    # Next steps
    print(f"\n📋 Next Steps:")
    if passed >= 2:
        print(f"   1. ✅ Integrate MODEL_AUTOPILOT_ROUTER_KIT")
        print(f"   2. ✅ Integrate SAFE_BRAIN_PROTOCOL_KIT") 
        print(f"   3. 🔧 Install optional dependencies if needed")
        print(f"   4. 🚀 Deploy to production!")
    else:
        print(f"   1. 🔧 Fix dependency issues: pip install -r requirements.txt")
        print(f"   2. 🧪 Re-run verification: python verify_systems.py")
        print(f"   3. 📞 Check logs for specific error details")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
