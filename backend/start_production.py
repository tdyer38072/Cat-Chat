#!/usr/bin/env python3
"""
CAT CHAT Production Startup Script
Launches the new modular production architecture
"""

import os
import sys
import logging
from pathlib import Path

def setup_environment():
    """Setup production environment"""
    print("🔧 CAT CHAT Production Startup")
    print("=" * 50)
    
    # Create required directories
    directories = ['data', 'logs', 'output']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Directory: {directory}")
    
    # Check for essential files
    essential_files = [
        'enhanced_memory_manager.py',
        'cat_chat_themes.json',
        'services/memory_service.py',
        'services/ai_service.py',
        'enterprise_brain/hierarchical_brain_manager.py',
        'enterprise_brain/collaboration_engine.py',
        'websocket_integration.py',
        'api/collaboration_routes.py'
    ]
    
    missing_files = []
    for file_path in essential_files:
        if not Path(file_path).exists():
            missing_files.append(file_path)
        else:
            print(f"✅ Essential file: {file_path}")
    
    if missing_files:
        print(f"\n⚠️  Missing files: {missing_files}")
        print("Some features may be limited")
    
    # Check environment variables
    env_vars = ['OPENAI_API_KEY', 'CLAUDE_API_KEY']
    available_services = []
    
    for var in env_vars:
        if os.getenv(var):
            available_services.append(var.replace('_API_KEY', '').lower())
            print(f"✅ {var}: Available")
        else:
            print(f"⚠️  {var}: Not set")
    
    if not available_services:
        print("\n❌ No AI API keys found!")
        print("Set OPENAI_API_KEY or CLAUDE_API_KEY environment variables")
        return False
    
    print(f"\n🤖 Available AI services: {', '.join(available_services)}")
    return True

if __name__ == "__main__":
    try:
        # Setup environment
        if not setup_environment():
            print("❌ Environment setup failed")
            sys.exit(1)
        
        print("\n🚀 Starting CAT CHAT Production Server...")
        print("Architecture: Modular Blueprint")
        print("Entry Point: app_production.py")
        print("-" * 50)
        
        # Import and run the production app
        from app_production import create_app
        
        app = create_app()
        
        # Get configuration
        host = os.getenv('HOST', '127.0.0.1')
        port = int(os.getenv('PORT', 5000))
        debug = os.getenv('DEBUG', 'False').lower() == 'true'
        
        print(f"\n🌐 Server Configuration:")
        print(f"   URL: http://{host}:{port}")
        print(f"   Mode: {'Development' if debug else 'Production'}")
        print(f"   Architecture: Modular Blueprint")
        
        print(f"\n🎯 Available Endpoints:")
        print(f"   Health: http://{host}:{port}/api/health")
        print(f"   Enhanced Health: http://{host}:{port}/api/health/enhanced")
        print(f"   Chat: http://{host}:{port}/api/chat")
        print(f"   Themes: http://{host}:{port}/api/themes")
        print(f"   Personas: http://{host}:{port}/api/personas")
        print(f"   Memory: http://{host}:{port}/api/memory/analytics")
        
        # Check if collaboration features are available
        collab_files_exist = all(Path(f).exists() for f in [
            'enterprise_brain/collaboration_engine.py',
            'api/collaboration_routes.py',
            'websocket_integration.py'
        ])
        
        if collab_files_exist:
            print(f"\n🤝 Collaboration Endpoints:")
            print(f"   Collaboration Status: http://{host}:{port}/api/collaboration/status")
            print(f"   Workspaces: http://{host}:{port}/api/collaboration/workspaces")
            print(f"   Knowledge Search: http://{host}:{port}/api/collaboration/knowledge/search")
            print(f"   Analytics: http://{host}:{port}/api/collaboration/analytics/collaboration")
        else:
            print(f"\n⚠️ Collaboration features not available (missing files)")
        
        print(f"\n🎉 CAT CHAT Production Server with Collaboration Ready!")
        print("=" * 50)
        
        # Check if WebSocket is available and start accordingly
        websocket_manager = app.config.get('WEBSOCKET_MANAGER')
        
        if websocket_manager and websocket_manager.socketio:
            print(f"\n🔌 Starting with WebSocket support...")
            # Start with SocketIO for WebSocket support
            websocket_manager.socketio.run(
                app,
                host=host,
                port=port,
                debug=debug,
                use_reloader=False  # Disable reloader for WebSocket
            )
        else:
            print(f"\n🌐 Starting with REST API only...")
            # Start regular Flask server
            app.run(
                host=host,
                port=port,
                debug=debug,
                threaded=True
            )
        
    except KeyboardInterrupt:
        print("\n🛑 Server shutdown requested by user")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all required files are in place")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Startup failed: {e}")
        sys.exit(1)
