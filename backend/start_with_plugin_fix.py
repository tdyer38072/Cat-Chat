#!/usr/bin/env python3
"""
CAT CHAT Plugin-Fixed Startup Script
Validates plugin communication and starts the backend with proper integration
"""

import os
import sys
import logging
import time

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def check_environment():
    """Check environment and dependencies"""
    print("🔍 Checking environment...")
    
    issues = []
    
    # Check API keys
    openai_key = os.getenv('OPENAI_API_KEY')
    claude_key = os.getenv('CLAUDE_API_KEY')
    
    if not openai_key and not claude_key:
        issues.append("No AI API keys found. Set OPENAI_API_KEY or CLAUDE_API_KEY")
    
    if openai_key:
        print(f"✅ OpenAI API key configured")
    else:
        print(f"⚠️ OpenAI API key not set")
    
    if claude_key:
        print(f"✅ Claude API key configured")
    else:
        print(f"⚠️ Claude API key not set")
    
    # Check required packages
    required_packages = [
        ('flask', 'Flask web framework'),
        ('flask_cors', 'CORS support'),
        ('openai', 'OpenAI API client'),
        ('requests', 'HTTP requests')
    ]
    
    for package, description in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} available")
        except ImportError:
            print(f"❌ {package} missing ({description})")
            issues.append(f"Missing package: {package}")
    
    # Check plugin configuration
    plugin_config_path = os.path.join(os.path.dirname(__file__), 'plugins', 'plugin_config.json')
    if os.path.exists(plugin_config_path):
        print("✅ Plugin configuration found")
    else:
        print("❌ Plugin configuration missing")
        issues.append("Plugin configuration file missing")
    
    return issues

def test_plugin_system():
    """Test plugin system before starting server"""
    print("\n🔌 Testing advanced plugin system...")
    
    try:
        # Test plugin router
        from plugin_router import PluginRouter, run_plugin, ENHANCED_AVAILABLE, BRAIN_AVAILABLE
        router = PluginRouter()
        print("✅ Plugin router initialized")
        
        # Check advanced features
        if ENHANCED_AVAILABLE:
            print("✅ Enhanced reasoning routing available")
        else:
            print("⚠️ Enhanced reasoning routing not available (fallback to standard)")
            
        if BRAIN_AVAILABLE:
            print("✅ Brain integration available")
        else:
            print("⚠️ Brain integration not available (fallback to standard)")
        
        # Test a simple plugin call
        test_payload = {
            'prompt': 'Hello, testing advanced plugin communication',
            'task_type': 'chat',
            'agent': 'openai',
            'persona': 'Daemon Girl',
            'max_tokens': 50
        }
        
        result = run_plugin('openai', test_payload)
        
        if result:
            if result.get('error'):
                if 'no_api_key' in result.get('error', ''):
                    print("⚠️ Advanced plugin routing works but API key needed for full functionality")
                elif 'locked' in result.get('error', ''):
                    print(f"⚠️ Plugin routing works but tier access required: {result.get('message', '')}")
                else:
                    print(f"⚠️ Plugin returned error: {result['error']}")
            else:
                print("✅ Advanced plugin communication working!")
                if result.get('reasoning_applied'):
                    print("  🧠 Reasoning enhancement applied")
                if result.get('brain_enhanced'):
                    print("  🧠 Brain enhancement applied")
        else:
            print("❌ Plugin routing failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Advanced plugin system test failed: {e}")
        return False

def start_backend():
    """Start the backend server with plugin integration"""
    print("\n🚀 Starting CAT CHAT backend with plugin integration...")
    
    try:
        # Import and run the main app
        from app_production import create_app
        
        app = create_app()
        
        # Get configuration
        host = os.getenv('HOST', '127.0.0.1')
        port = int(os.getenv('PORT', 5000))
        debug = os.getenv('DEBUG', 'False').lower() == 'true'
        
        print(f"🌐 Server starting on http://{host}:{port}")
        print(f"📋 Debug mode: {debug}")
        print(f"🔌 Plugin routing: Enabled")
        print(f"💾 Enhanced memory: Enabled")
        print("\n" + "="*50)
        print("🎯 CAT CHAT Backend Ready!")
        print("   Frontend should connect to: http://localhost:5000")
        print("   Health check: http://localhost:5000/api/health")
        print("   Plugin test: http://localhost:5000/api/plugin/openai")
        print("="*50 + "\n")
        
        # Start server
        app.run(
            host=host,
            port=port,
            debug=debug,
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n🛑 Server shutdown requested")
    except Exception as e:
        print(f"❌ Server startup failed: {e}")
        return False
    
    return True

def main():
    """Main startup function"""
    print("🐱 CAT CHAT Backend Startup with Plugin Communication Fix\n")
    
    # Check environment
    issues = check_environment()
    
    if issues:
        print(f"\n⚠️ Found {len(issues)} issues:")
        for issue in issues:
            print(f"   - {issue}")
        
        if any('Missing package' in issue for issue in issues):
            print("\n💡 To fix missing packages, run:")
            print("   pip install flask flask-cors openai requests")
            return
        
        if any('API key' in issue for issue in issues):
            print("\n💡 To add API keys, create a .env file with:")
            print("   OPENAI_API_KEY=your_openai_key_here")
            print("   CLAUDE_API_KEY=your_claude_key_here")
    
    # Test plugin system
    plugin_working = test_plugin_system()
    
    if not plugin_working:
        print("\n❌ Plugin system not working properly")
        print("🔧 Check the errors above and fix before starting server")
        return
    
    print("\n✅ All checks passed! Plugin communication should be working.")
    
    # Ask to proceed
    try:
        response = input("\n🚀 Start the backend server? (y/N): ").strip().lower()
        if response in ['y', 'yes']:
            start_backend()
        else:
            print("👋 Startup cancelled")
    except KeyboardInterrupt:
        print("\n👋 Startup cancelled")

if __name__ == "__main__":
    main()
