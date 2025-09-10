import React, { useState, useEffect, useCallback } from 'react';
import ChatInput from './ChatInput.jsx';
import ChatAgent from './ChatAgent.jsx';
import TickerTape from './TickerTape.jsx';
import HelperBotWidget from './HelperBotWidget.jsx';
import CampfireBotWidget from './CampfireBotWidget.jsx';
import MemoryVault from './MemoryVault.jsx';
import FireLaneModal from './FireLaneModal.jsx';
import PluginLoginModal from './PluginLoginModal.jsx';
import RightSidebar from './RightSidebar.jsx';
import { useApp } from '../App.jsx';
import { useI18n, LanguageSelector } from '../hooks/useI18n.jsx';
import { apiRequest, API_ENDPOINTS, PLUGIN_CONFIG } from '../config.js';

export default function MainLayout() {
  const { activeAgent, setActiveAgent, apiStatus, featuresAvailable, setCurrentView } = useApp();
  const { t, language, languages } = useI18n();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(true);  // Start collapsed like Claude/OpenAI
  const [rightSidebarCollapsed, setRightSidebarCollapsed] = useState(true);  // Start collapsed
  const [modalPlugin, setModalPlugin] = useState(null);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showFireLane, setShowFireLane] = useState(false);
  const [plugins, setPlugins] = useState([]);
  const [currentMode, setCurrentMode] = useState('chat'); // chat, voice, code, multimodal
  const [voiceRecording, setVoiceRecording] = useState(false);
  const [showAdvancedFeatures, setShowAdvancedFeatures] = useState(false);

  // Language formality helper
  const getLanguageFormality = (lang) => {
    const formalityMap = {
      'ja': 'polite', 'de': 'formal', 'ko': 'formal', 'es': 'neutral', 
      'fr': 'neutral', 'pt': 'neutral', 'zh': 'neutral', 'ru': 'neutral', 
      'it': 'neutral', 'en': 'casual'
    };
    return formalityMap[lang.split('-')[0]] || 'neutral';
  };

  // Load available plugins from backend
  useEffect(() => {
    loadPlugins();
  }, []);

  const loadPlugins = async () => {
    try {
      const response = await apiRequest(API_ENDPOINTS.plugins.list);
      if (response.plugins) {
        setPlugins(Object.entries(response.plugins).map(([id, info]) => ({
          id, ...info, ...PLUGIN_CONFIG[id]
        })));
      }
    } catch (error) {
      console.error('Failed to load plugins:', error);
      // Use local config as fallback
      setPlugins(Object.entries(PLUGIN_CONFIG).map(([id, config]) => ({
        id, ...config
      })));
    }
  };

  // Enhanced message handling with multilingual AI support
  const handleSend = useCallback(async (message, mode = currentMode) => {
    if (!message.trim()) return;
    
    const userMessage = { role: 'user', content: message, timestamp: Date.now(), mode };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      let response;
      const languageContext = {
        user_language: language,
        language_name: languages[language]?.name || 'English',
        cultural_context: {
          region: languages[language]?.region || 'US',
          formality: getLanguageFormality(language),
          rtl: languages[language]?.rtl || false
        }
      };
      
      const systemPrompt = `You are CAT CHAT v2.0, an advanced AI assistant with multi-modal capabilities. The user's preferred language is ${languageContext.language_name} (${language}). Please respond naturally in ${languageContext.language_name} unless the user specifically asks for English. Adapt your tone to be culturally appropriate for ${languageContext.cultural_context.region}.`;
      
      // Route to appropriate API based on mode
      switch (mode) {
        case 'voice':
          // Handle voice input differently
          response = await apiRequest('/api/voice/conversation', {
            method: 'POST',
            body: JSON.stringify({
              text: message,
              persona_id: activeAgent,
              language_context: languageContext
            })
          });
          break;
          
        case 'code':
          // Check if this looks like code to execute
          if (message.includes('```') || message.toLowerCase().includes('execute') || message.toLowerCase().includes('run code')) {
            response = await apiRequest('/api/code/execute', {
              method: 'POST',
              body: JSON.stringify({
                code: message,
                language: 'python', // Default, could be detected
                context: { persona: activeAgent }
              })
            });
          } else {
            // Regular chat with code context
            response = await apiRequest(API_ENDPOINTS.chat, {
              method: 'POST',
              body: JSON.stringify({
                message: message,
                system_prompt: systemPrompt + " You are especially good at helping with code and programming tasks.",
                language_context: languageContext,
                context: { agent: activeAgent, history: messages.slice(-10), mode: 'code' }
              })
            });
          }
          break;
          
        case 'multimodal':
          // Handle multimodal requests
          response = await apiRequest(API_ENDPOINTS.chat, {
            method: 'POST',
            body: JSON.stringify({
              message: message,
              system_prompt: systemPrompt + " You can help with image generation, analysis, and visual content creation.",
              language_context: languageContext,
              context: { agent: activeAgent, history: messages.slice(-10), mode: 'multimodal' }
            })
          });
          break;
          
        default:
          // Regular chat
          response = await apiRequest(API_ENDPOINTS.chat, {
            method: 'POST',
            body: JSON.stringify({
              message: message,
              system_prompt: systemPrompt,
              language_context: languageContext,
              context: { agent: activeAgent, history: messages.slice(-10), mode }
            })
          });
      }

      const assistantMessage = {
        role: 'assistant',
        content: response.message || response.response || response.result || t('chat.no_response'),
        timestamp: Date.now(),
        language: language,
        mode: mode,
        metadata: response.metadata || {}
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: t('chat.error', { message: error.message }),
        timestamp: Date.now(),
        error: true,
        mode
      }]);
    } finally {
      setIsLoading(false);
    }
  }, [activeAgent, messages, language, languages, t, currentMode]);

  // Plugin authentication handler
  const handlePluginAuth = useCallback(async (plugin, credentials) => {
    try {
      localStorage.setItem(plugin.keyName, credentials);
      await apiRequest(API_ENDPOINTS.plugins.enable(plugin.id), { method: 'POST' });
      await loadPlugins();
      return true;
    } catch (error) {
      console.error('Plugin auth error:', error);
      return false;
    }
  }, []);

  // Voice recording handler
  const handleVoiceToggle = useCallback(async () => {
    if (!featuresAvailable.voiceConversations) return;
    
    setVoiceRecording(!voiceRecording);
    if (!voiceRecording) {
      setCurrentMode('voice');
      // Start voice recording logic would go here
    } else {
      // Stop recording and process
    }
  }, [voiceRecording, featuresAvailable.voiceConversations]);

  // Categorize plugins for sidebar
  const categorizedPlugins = {
    ai: plugins.filter(p => ['openai', 'claude'].includes(p.id)),
    knowledge: plugins.filter(p => ['drive', 'notion'].includes(p.id)),
    automation: plugins.filter(p => ['make', 'github'].includes(p.id)),
    media: plugins.filter(p => ['whisper', 'elevenlabs'].includes(p.id))
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200 z-40">
        <div className="px-6 py-4">
          <div className="flex items-center justify-between">
            {/* Left side - Logo and title */}
            <div className="flex items-center gap-4">
              <button 
                onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
                className="btn btn-ghost btn-sm lg:hidden"
              >
                ☰
              </button>
              
              <div className="flex items-center gap-3">
                <span className="text-2xl">🐱</span>
                <div>
                  <h1 className="text-xl font-bold text-primary-600">CAT CHAT v2.0</h1>
                  <p className="text-xs text-gray-500">Complete AI Platform</p>
                </div>
              </div>
            </div>

            {/* Center - Mode Selector */}
            <div className="hidden md:flex items-center gap-2 bg-gray-100 rounded-lg p-1">
              <button
                onClick={() => setCurrentMode('chat')}
                className={`btn btn-sm ${currentMode === 'chat' ? 'bg-white shadow-sm' : 'btn-ghost'}`}
              >
                💬 Chat
              </button>
              {featuresAvailable.voiceConversations && (
                <button
                  onClick={() => setCurrentMode('voice')}
                  className={`btn btn-sm ${currentMode === 'voice' ? 'bg-white shadow-sm' : 'btn-ghost'}`}
                >
                  🎤 Voice
                </button>
              )}
              {featuresAvailable.codeExecution && (
                <button
                  onClick={() => setCurrentMode('code')}
                  className={`btn btn-sm ${currentMode === 'code' ? 'bg-white shadow-sm' : 'btn-ghost'}`}
                >
                  💻 Code
                </button>
              )}
              {featuresAvailable.multiModalAI && (
                <button
                  onClick={() => setCurrentMode('multimodal')}
                  className={`btn btn-sm ${currentMode === 'multimodal' ? 'bg-white shadow-sm' : 'btn-ghost'}`}
                >
                  🎨 Visual
                </button>
              )}
            </div>

            {/* Right side - Status and controls */}
            <div className="flex items-center gap-3">
              <LanguageSelector />
              
              <div className={`status-indicator ${
                apiStatus === 'connected' ? 'status-success' : 'status-error'
              }`}>
                <div className={`w-2 h-2 rounded-full ${
                  apiStatus === 'connected' ? 'bg-success-500' : 'bg-error-500'
                }`} />
                {apiStatus === 'connected' ? 'Online' : 'Offline'}
              </div>
              
              <button 
                onClick={() => setCurrentView('landing')}
                className="btn btn-ghost btn-sm"
              >
                🏠
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Ticker */}
      <div className="bg-gray-50 border-b border-gray-200 px-6 py-2">
        <TickerTape />
      </div>

      {/* Main Content Area */}
      <div className="flex flex-1 overflow-hidden">
        {/* Left Sidebar */}
        <aside className={`${sidebarCollapsed ? 'w-12' : 'w-64'} bg-gray-900 text-white flex-shrink-0 transition-all duration-300 overflow-y-auto shadow-lg z-50`}>
          <div className="p-4">
            {/* Collapse button */}
            <button 
              onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
              className={`w-full mb-4 btn btn-ghost text-gray-400 hover:text-white ${sidebarCollapsed ? 'justify-center px-1' : 'justify-start'}`}
              title={sidebarCollapsed ? 'Expand Sidebar' : 'Collapse Sidebar'}
            >
              {sidebarCollapsed ? '→' : '←'} {!sidebarCollapsed && 'Collapse'}
            </button>

            {sidebarCollapsed ? (
              /* Collapsed state - icons only */
              <div className="space-y-3">
                {featuresAvailable.firelaneBuilder && (
                  <button
                    onClick={() => setCurrentView('firelane')}
                    className="w-full btn btn-ghost btn-sm text-gray-300 hover:text-white hover:bg-gray-800 justify-center px-1"
                    title="Workflow Builder"
                  >
                    🔥
                  </button>
                )}
                <button
                  onClick={() => setActiveAgent('openai')}
                  className={`w-full btn btn-ghost btn-sm justify-center px-1 ${
                    activeAgent === 'openai' 
                      ? 'bg-gray-800 text-white' 
                      : 'text-gray-300 hover:text-white hover:bg-gray-800'
                  }`}
                  title="OpenAI Assistant"
                >
                  🤖
                </button>
                <button
                  onClick={() => setActiveAgent('claude')}
                  className={`w-full btn btn-ghost btn-sm justify-center px-1 ${
                    activeAgent === 'claude' 
                      ? 'bg-gray-800 text-white' 
                      : 'text-gray-300 hover:text-white hover:bg-gray-800'
                  }`}
                  title="Claude Assistant"
                >
                  🧠
                </button>
                <button
                  onClick={() => setCurrentView('enhanced')}
                  className="w-full btn btn-ghost btn-sm text-gray-300 hover:text-white hover:bg-gray-800 justify-center px-1"
                  title="Memory System"
                >
                  🧠
                </button>
              </div>
            ) : (
              <>
                {/* Quick Actions */}
                <div className="mb-6">
                  <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
                    Quick Actions
                  </h3>
                  <div className="space-y-2">
                    {featuresAvailable.firelaneBuilder && (
                      <button
                        onClick={() => setCurrentView('firelane')}
                        className="w-full btn btn-ghost text-left justify-start text-gray-300 hover:text-white hover:bg-gray-800"
                      >
                        🔥 Workflow Builder
                      </button>
                    )}
                    <button
                      onClick={() => setShowAdvancedFeatures(!showAdvancedFeatures)}
                      className="w-full btn btn-ghost text-left justify-start text-gray-300 hover:text-white hover:bg-gray-800"
                    >
                      ⚡ Advanced Features
                    </button>
                    {showAdvancedFeatures && (
                      <div className="pl-4 space-y-1">
                        {featuresAvailable.comprehensiveBots && (
                          <button className="w-full btn btn-ghost btn-sm text-left justify-start text-gray-400 hover:text-white">
                            🤖 Bot Dashboard
                          </button>
                        )}
                        <button 
                          onClick={() => setCurrentView('enhanced')}
                          className="w-full btn btn-ghost btn-sm text-left justify-start text-gray-400 hover:text-white"
                        >
                          🧠 Memory System
                        </button>
                      </div>
                    )}
                  </div>
                </div>

                {/* AI Agents */}
                <div className="mb-6">
                  <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
                    AI Agents
                  </h3>
                  <div className="space-y-1">
                    {categorizedPlugins.ai.map(plugin => (
                      <button
                        key={plugin.id}
                        onClick={() => {
                          if (plugin.requiresKey && !localStorage.getItem(plugin.keyName)) {
                            setModalPlugin(plugin);
                          } else {
                            setActiveAgent(plugin.id);
                          }
                        }}
                        className={`w-full btn btn-ghost text-left justify-start ${
                          activeAgent === plugin.id 
                            ? 'bg-gray-800 text-white' 
                            : 'text-gray-300 hover:text-white hover:bg-gray-800'
                        }`}
                      >
                        <span className="mr-2">{plugin.icon}</span>
                        {plugin.name}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Knowledge & Tools */}
                <div className="mb-6">
                  <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
                    Knowledge & Tools
                  </h3>
                  <div className="space-y-1">
                    {[...categorizedPlugins.knowledge, ...categorizedPlugins.automation].map(plugin => (
                      <button
                        key={plugin.id}
                        onClick={() => setModalPlugin(plugin)}
                        className="w-full btn btn-ghost text-left justify-start text-gray-300 hover:text-white hover:bg-gray-800"
                      >
                        <span className="mr-2">{plugin.icon}</span>
                        {plugin.name}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Media & Communication */}
                {categorizedPlugins.media.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">
                      Media & Voice
                    </h3>
                    <div className="space-y-1">
                      {categorizedPlugins.media.map(plugin => (
                        <button
                          key={plugin.id}
                          onClick={() => setModalPlugin(plugin)}
                          className="w-full btn btn-ghost text-left justify-start text-gray-300 hover:text-white hover:bg-gray-800"
                        >
                          <span className="mr-2">{plugin.icon}</span>
                          {plugin.name}
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        </aside>

        {/* Main Chat Area */}
        <main className="flex-1 flex flex-col bg-white">
          {/* Chat Header */}
          <div className="border-b border-gray-200 px-6 py-4 bg-gray-50">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center">
                  {activeAgent === 'openai' ? '🤖' : activeAgent === 'claude' ? '🧠' : '🐱'}
                </div>
                <div>
                  <h2 className="font-semibold text-gray-900">
                    {activeAgent === 'openai' ? 'OpenAI Assistant' : 
                     activeAgent === 'claude' ? 'Claude Assistant' : 'CAT CHAT AI'}
                  </h2>
                  <p className="text-sm text-gray-500">
                    Mode: {currentMode} • {isLoading ? 'Thinking...' : 'Ready'}
                  </p>
                </div>
              </div>
              
              <div className="flex items-center gap-2">
                {featuresAvailable.voiceConversations && (
                  <button
                    onClick={handleVoiceToggle}
                    className={`btn btn-sm ${voiceRecording ? 'bg-error-500 text-white' : 'btn-outline'}`}
                  >
                    🎤 {voiceRecording ? 'Stop' : 'Voice'}
                  </button>
                )}
                
                <button 
                  onClick={() => setRightSidebarCollapsed(!rightSidebarCollapsed)}
                  className="btn btn-ghost btn-sm"
                >
                  {rightSidebarCollapsed ? '←' : '→'}
                </button>
              </div>
            </div>
          </div>

          {/* Chat Messages */}
          <div className="flex-1 overflow-y-auto p-6">
            <ChatAgent 
              messages={messages}
              isLoading={isLoading}
              activeAgent={activeAgent}
              currentMode={currentMode}
            />
          </div>

          {/* Chat Input */}
          <div className="border-t border-gray-200">
            <ChatInput 
              onSend={(message) => handleSend(message, currentMode)}
              onLaunchLane={() => setShowFireLane(true)}
              disabled={apiStatus !== 'connected' || isLoading}
              currentMode={currentMode}
              voiceRecording={voiceRecording}
              onVoiceToggle={handleVoiceToggle}
              featuresAvailable={featuresAvailable}
            />
          </div>
        </main>

        {/* Right Sidebar */}
        <aside className={`${rightSidebarCollapsed ? 'w-12' : 'w-72'} bg-white border-l border-gray-200 flex-shrink-0 overflow-y-auto shadow-lg transition-all duration-300`}>
          {rightSidebarCollapsed ? (
            /* Collapsed right sidebar - icons only */
            <div className="p-2 space-y-3">
              <button
                onClick={() => setRightSidebarCollapsed(false)}
                className="w-full btn btn-ghost btn-sm text-gray-600 hover:text-gray-900 justify-center px-1"
                title="Expand Memory & Tools"
              >
                ←
              </button>
              <button
                className="w-full btn btn-ghost btn-sm text-gray-600 hover:text-gray-900 justify-center px-1"
                title="Memory Vault"
              >
                🧠
              </button>
              <button
                className="w-full btn btn-ghost btn-sm text-gray-600 hover:text-gray-900 justify-center px-1"
                title="Brain Dashboard"
              >
                📊
              </button>
            </div>
          ) : (
            <RightSidebar onCollapse={() => setRightSidebarCollapsed(true)}>
              <MemoryVault />
            </RightSidebar>
          )}
        </aside>
      </div>

      {/* Floating Widgets */}
      <HelperBotWidget />
      <CampfireBotWidget />

      {/* Modals */}
      {modalPlugin && (
        <PluginLoginModal
          plugin={modalPlugin}
          onClose={() => setModalPlugin(null)}
          onSave={(credentials) => handlePluginAuth(modalPlugin, credentials)}
        />
      )}

      {showFireLane && (
        <FireLaneModal 
          isOpen={showFireLane}
          onClose={() => setShowFireLane(false)}
        />
      )}
    </div>
  );
}