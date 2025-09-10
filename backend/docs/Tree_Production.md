{
  `path`: `C:\\CatChat_V1.11\\folder_map_production.json`,
  `content`: `{
  \"backend\": {
    \"🚀 PRODUCTION CORE\": [
      \"core/app.py - Main production Flask application\",
      \"core/config.py - Production configuration management\", 
      \"core/health.py - Health monitoring & circuit breakers\",
      \"production_start.py - Easy production startup script\"
    ],
    \"🔧 SERVICES LAYER\": [
      \"services/ai_service.py - Unified OpenAI/Claude with failover\",
      \"services/memory_service.py - SQLite conversation persistence\",
      \"services/brain_service.py - Pattern learning & training system\"
    ],
    \"🌐 API LAYER\": [
      \"api/chat_routes.py - Chat endpoints (/api/chat)\",
      \"api/brain_routes.py - Brain training endpoints\", 
      \"api/health_routes.py - System health & monitoring\"
    ],
    \"🛠️ UTILITIES\": [
      \"utils/error_handler.py - Production error handling\"
    ],
    \"📊 DATA & STORAGE\": [
      \"data/memory.db - SQLite conversation database\",
      \"data/brain/patterns.json - Learned patterns storage\",
      \"logs/catchat.log - Application log file\"
    ],
    \"🔑 CONFIGURATION\": [
      \".env - Environment variables & API keys\",
      \"PRODUCTION_MIGRATION_GUIDE.md - Migration instructions\"
    ],
    \"🗂️ LEGACY COMPONENTS (Still Used)\": [
      \"app.py - Legacy main app (fallback)\",
      \"plugin_router.py - Plugin routing system\", 
      \"memory_manager.py - Memory management\",
      \"behavior_daemon.py - Background behaviors\",
      \"enhanced_memory_manager.py - Enhanced memory features\",
      \"vector_memory.py - Vector storage system\"
    ],
    \"🔌 PLUGINS\": [
      \"plugins/openai_plugin.py - OpenAI integration\",
      \"plugins/claude_plugin.py - Claude integration\", 
      \"plugins/whisper_plugin.py - Voice processing\",
      \"plugins/elevenlabs_plugin.py - Text-to-speech\",
      \"plugins/plugin_config.json - Plugin configuration\"
    ],
    \"🤖 AUTOMATION\": [
      \"bots/agent_trigger_bot.py - Agent automation\",
      \"bots/fireclip_bot.py - Media processing\",
      \"bots/gui_cleaner.py - Interface maintenance\"
    ],
    \"🏗️ INFRASTRUCTURE\": [
      \"infra/agent_listener.py - Event processing\",
      \"infra/container_runner.py - Container management\", 
      \"infra/startup_check.py - System validation\"
    ],
    \"📚 SUPPORT FILES\": [
      \"requirements.txt - Python dependencies\",
      \"folder_map.json - Directory mapping\",
      \"docs/ - Documentation files\"
    ],
    \"🗂️ DEPRECATED (Safe to Delete)\": [
      \"deprecated/app_*.py - Old app versions\",
      \"deprecated/brain_*.py - Old brain components\",
      \"deprecated/missing_routes.py - Obsolete files\"
    ]
  },
  \"frontend\": {
    \"🏗️ BUILT FILES\": [
      \"dist/index.html - Main HTML file\",
      \"dist/assets/ - CSS, JS, images\"
    ],
    \"📝 SOURCE CODE\": [
      \"src/App.jsx - Main React component\",
      \"src/main.jsx - Entry point\",
      \"src/components/ - React components\",
      \"src/hooks/ - React hooks\",
      \"src/data/ - Static data\"
    ],
    \"🌐 PUBLIC ASSETS\": [
      \"public/index.html - HTML template\",
      \"public/config/ - Frontend config\"
    ],
    \"⚙️ CONFIGURATION\": [
      \"package.json - Dependencies\", 
      \"vite.config.mjs - Build configuration\",
      \"electron-main.cjs - Desktop app\"
    ]
  },
  \"🎯 QUICK START COMMANDS\": {
    \"Production System (Recommended)\": \"cd backend && python production_start.py\",
    \"Legacy System (Fallback)\": \"cd backend && python app.py\",
    \"Health Check\": \"GET http://localhost:5000/api/health\",
    \"Chat API\": \"POST http://localhost:5000/api/chat\"
  },
  \"🔑 CRITICAL ENDPOINTS\": {
    \"Main Interface\": \"http://localhost:5000\",
    \"Health Monitoring\": \"http://localhost:5000/api/health\", 
    \"System Status\": \"http://localhost:5000/api/status\",
    \"Brain Training\": \"http://localhost:5000/api/brain/training/modes\",
    \"Chat History\": \"http://localhost:5000/api/chat/history\"
  },
  \"📊 MONITORING & DEBUG\": {
    \"Real-time Health\": \"/api/health - Comprehensive system status\",
    \"Service Metrics\": \"/api/metrics - Detailed performance data\", 
    \"Circuit Breakers\": \"/api/health - Shows failover status\",
    \"Application Logs\": \"logs/catchat.log - File-based logging\",
    \"Error Tracking\": \"Built into all API responses\"
  },
  \"version\": \"1.11-production\",
  \"architecture\": \"Clean Production Architecture\",
  \"status\": \"🚀 Production Ready - No More Crashes!\",
  \"last_updated\": \"2025-09-06\",
  \"notes\": \"Clean separation of concerns with core/services/api layers. All legacy components moved to deprecated/ folder. Start with 'python production_start.py' for best experience.\"
}
`
}