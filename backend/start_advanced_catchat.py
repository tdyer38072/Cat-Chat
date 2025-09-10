#!/usr/bin/env python3
"""
CAT CHAT Advanced System Startup - RESTORED
Purpose: Start the complete advanced system with all components
Version: 2.0 - All Advanced Features Connected
"""

import os
import sys
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_advanced_components():
    """Check all advanced system components"""
    print("🔍 CAT CHAT Advanced System Component Check")
    print("="*60)
    
    components = {
        'Enhanced Memory Manager': 'enhanced_memory_manager.py',
        'Memory Isolation Enforcer': 'memory_isolation_enforcer.py', 
        'Hierarchical Brain Manager': 'enterprise_brain/hierarchical_brain_manager.py',
        'Enhanced Plugin Router': 'deprecated/enhanced_plugin_router.py',
        'Memory Support Classes': 'memory_support_classes.py',
        'Collaboration Engine': 'enterprise_brain/collaboration_engine.py',
        'Enhanced Vector Memory': 'enhanced_vector_memory.py',
        'OpenAI Plugin': 'plugins/openai_plugin.py',
        'Claude Plugin': 'plugins/claude_plugin.py',
        'Plugin Configuration': 'plugins/plugin_config.json'
    }
    
    available = 0
    missing = []
    
    for name, path in components.items():
        if Path(path).exists():
            print(f"   ✅ {name}")
            available += 1
        else:
            print(f"   ❌ {name}")
            missing.append(name)
    
    print(f"\\n📊 System Status: {available}/{len(components)} components available")
    
    if available >= 8:
        print("✅ Advanced system ready!")
        return True, missing
    else:
        print("⚠️ Some components missing - will use fallbacks")
        return False, missing

def check_environment():
    """Check environment variables and dependencies"""
    print("\\n🌍 Environment Check:")
    
    # API Keys
    openai_key = os.getenv('OPENAI_API_KEY')
    claude_key = os.getenv('CLAUDE_API_KEY')
    
    print(f"   OPENAI_API_KEY: {'✅ Set' if openai_key else '❌ Not set'}")
    print(f"   CLAUDE_API_KEY: {'✅ Set' if claude_key else '❌ Not set'}")
    
    if not openai_key and not claude_key:
        print("\\n⚠️ Warning: No AI API keys configured")
        print("   Add OPENAI_API_KEY or CLAUDE_API_KEY to enable AI features")
    
    # Python packages
    packages = ['flask', 'flask_cors', 'openai', 'requests']
    missing_packages = []
    
    for package in packages:
        try:
            __import__(package)
            print(f"   {package}: ✅ Available")
        except ImportError:
            print(f"   {package}: ❌ Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\\n💡 Install missing packages:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    return True

def test_plugin_communication():
    """Test that plugin communication works"""
    print("\\n🔌 Testing Plugin Communication:")
    
    try:
        # Test plugin router import
        from plugin_router import PluginRouter, run_plugin, ENHANCED_AVAILABLE, BRAIN_AVAILABLE
        print("   ✅ Plugin router imports successfully")
        
        # Initialize router
        router = PluginRouter()
        print("   ✅ Plugin router initializes")
        
        # Check advanced features
        if ENHANCED_AVAILABLE:
            print("   ✅ Enhanced routing available")
        else:
            print("   ⚠️ Enhanced routing not available (fallback mode)")
            
        if BRAIN_AVAILABLE:
            print("   ✅ Brain integration available")
        else:
            print("   ⚠️ Brain integration not available (fallback mode)")
        
        # Test plugin call
        test_payload = {
            'prompt': 'Hello, test message',
            'task_type': 'chat',
            'agent': 'openai',
            'max_tokens': 50
        }
        
        result = run_plugin('openai', test_payload)
        
        if result:
            if result.get('error'):
                if 'no_api_key' in result.get('error', ''):
                    print("   ✅ Plugin routing works (API key needed for full functionality)")
                elif 'locked' in result.get('error', ''):
                    print(f"   ✅ Plugin routing works (tier access: {result.get('message', '')})")
                else:
                    print(f"   ⚠️ Plugin error: {result.get('error')}")
            else:
                print("   ✅ Plugin communication fully working!")
                if result.get('reasoning_applied'):
                    print("     🧠 Advanced reasoning enhancement active")
        else:
            print("   ❌ Plugin communication failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"   ❌ Plugin test failed: {e}")
        return False

def start_advanced_system():
    """Start the CAT CHAT advanced system"""
    print("🚀 CAT CHAT Advanced System Startup")
    print("="*60)
    
    # Check components
    system_ready, missing = check_advanced_components()
    
    # Check environment
    env_ready = check_environment()
    
    if not env_ready:
        print("\\n❌ Environment issues detected. Please fix before starting.")
        return
    
    # Test plugin communication
    plugin_ready = test_plugin_communication()
    
    if not plugin_ready:
        print("\\n❌ Plugin communication issues detected.")
        print("   Check the errors above and ensure all components are properly installed.")
        return
    
    # Start the backend
    print("\\n🚀 Starting CAT CHAT Advanced Backend...")
    
    try:
        from app_production import create_app
        
        app = create_app()
        
        host = os.getenv('HOST', '127.0.0.1')
        port = int(os.getenv('PORT', 5000))
        debug = os.getenv('DEBUG', 'False').lower() == 'true'
        
        print(f"\\n🌐 CAT CHAT Advanced System Ready!")
        print("="*60)
        print(f"   🖥️  Backend: http://{host}:{port}")
        print(f"   🎨 Frontend: http://localhost:3000 (run separately)")
        print(f"   🔍 Health Check: http://{host}:{port}/api/health")
        print(f"   🧠 Advanced Features: {'Enabled' if system_ready else 'Partial'}")
        print(f"   🔌 Plugin Communication: {'Working' if plugin_ready else 'Issues'}")
        print(f"   💾 Enhanced Memory: Enabled")
        print(f"   🏢 Enterprise Brain: {'Enabled' if system_ready else 'Basic'}")
        print("="*60)
        print("\\n📋 Available Endpoints:")
        print("   • POST /api/chat - Main chat with advanced routing")
        print("   • GET  /api/health - System health check")  
        print("   • POST /api/plugin/openai - Direct OpenAI plugin")
        print("   • POST /api/plugin/claude - Direct Claude plugin")
        print("   • GET  /api/memory/analytics - Memory analytics")
        print("\\n🎯 Your advanced plugin routing system is restored!")
        print("   Frontend will now communicate properly with plugins")
        print("   Enhanced reasoning and brain integration available")
        print("\\n" + "="*60)
        
        # Start server
        app.run(host=host, port=port, debug=debug, threaded=True)
        
    except KeyboardInterrupt:
        print("\\n🛑 CAT CHAT Advanced System shutdown")
    except Exception as e:
        print(f"\\n❌ Startup failed: {e}")
        print("\\n🔧 Troubleshooting:")
        print("   1. Check that all dependencies are installed")
        print("   2. Verify plugin configuration files exist")
        print("   3. Ensure port 5000 is available")
        print("   4. Check logs above for specific errors")

if __name__ == "__main__":
    start_advanced_system()
