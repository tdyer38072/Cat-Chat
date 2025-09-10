// [CLAUDE ENHANCEMENT] - Fixed imports and API integration
import React, { useState, useEffect, useCallback } from 'react';
import ChatInput from './ChatInput.jsx';
import ChatAgent from './ChatAgent.jsx';
import TickerTape from './TickerTape.jsx';
import HelperBotWidget from './HelperBotWidget.jsx';
import MemoryVault from './MemoryVault.jsx';
import FireLaneModal from './FireLaneModal.jsx';
import PluginLoginModal from './PluginLoginModal.jsx';
import RightSidebar from './RightSidebar.jsx';
import { useApp } from '../App.jsx';
import { apiRequest, API_ENDPOINTS, PLUGIN_CONFIG } from '../config.js';

export default function MainLayout() {
  const { activeAgent, setActiveAgent, apiStatus } = useApp();
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [modalPlugin, setModalPlugin] = useState(null);
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [showFireLane, setShowFireLane] = useState(false);
  const [plugins, setPlugins] = useState([]);

  // [CLAUDE ENHANCEMENT] - Load available plugins from backend
  useEffect(() => {
    loadPlugins();
  }, []);

  const loadPlugins = async () => {
    try {
      const response = await apiRequest(API_ENDPOINTS.plugins.list);
      if (response.plugins) {
        setPlugins(Object.entries(response.plugins).map(([id, info]) => ({
          id,
          ...info,
          ...PLUGIN_CONFIG[id]
        })));
      }
    } catch (error) {
      console.error('Failed to load plugins:', error);
      // Use local config as fallback
      setPlugins(Object.entries(PLUGIN_CONFIG).map(([id, config]) => ({
        id,
        ...config
      })));
    }
  };

  // [CLAUDE ENHANCEMENT] - Fixed message handling with proper API integration
  const handleSend = useCallback(async (message) => {
    if (!message.trim()) return;
    
    const userMessage = { role: 'user', content: message, timestamp: Date.now() };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      // [CLAUDE ENHANCEMENT] - Use proper API endpoint
      const response = await apiRequest(API_ENDPOINTS.chat, {
        method: 'POST',
        body: JSON.stringify({
          message: message,
          context: {
            agent: activeAgent,
            history: messages.slice(-10) // Send last 10 messages for context
          }
        })
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.message || response.response || 'No response received',
        timestamp: Date.now()
      };
      
      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Chat error:', error);
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: `Error: ${error.message}`,
        timestamp: Date.now(),
        error: true
      }]);
    } finally {
      setIsLoading(false);
    }
  }, [activeAgent, messages]);

  // [CLAUDE ENHANCEMENT] - Plugin authentication handler
  const handlePluginAuth = useCallback(async (plugin, credentials) => {
    try {
      // Save credentials locally
      localStorage.setItem(plugin.keyName, credentials);
      
      // Enable plugin on backend
      await apiRequest(API_ENDPOINTS.plugins.enable(plugin.id), {
        method: 'POST'
      });
      
      // Reload plugins
      await loadPlugins();
      
      return true;
    } catch (error) {
      console.error('Plugin auth error:', error);
      return false;
    }
  }, []);

  // [CLAUDE ENHANCEMENT] - Categorize plugins for sidebar
  const categorizedPlugins = {
    ai: plugins.filter(p => ['openai', 'claude'].includes(p.id)),
    knowledge: plugins.filter(p => ['drive', 'notion'].includes(p.id)),
    automation: plugins.filter(p => ['make', 'github'].includes(p.id)),
    media: plugins.filter(p => ['whisper', 'elevenlabs'].includes(p.id))
  };

  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      height: '100vh', 
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      background: '#f5f5f5'
    }}>
      {/* Header */}
      <header style={{ 
        background: 'white', 
        padding: '0.75rem 1.5rem', 
        display: 'flex', 
        alignItems: 'center', 
        gap: '1rem', 
        borderBottom: '1px solid #e0e0e0',
        boxShadow: '0 1px 3px rgba(0,0,0,0.05)'
      }}>
        <img 
          src="/static/icon.png" 
          alt="CatChat" 
          style={{ height: 32, width: 32 }}
          onError={(e) => { e.target.style.display = 'none' }}
        />
        <h1 style={{ 
          fontSize: '1.5rem', 
          fontWeight: '600', 
          color: '#2563eb',
          margin: 0
        }}>
          CAT CHAT
        </h1>
        
        {/* [CLAUDE ENHANCEMENT] - API Status indicator */}
        <div style={{ marginLeft: 'auto', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span style={{ 
            width: 8, 
            height: 8, 
            borderRadius: '50%',
            background: apiStatus === 'connected' ? '#10b981' : '#ef4444'
          }} />
          <span style={{ fontSize: '0.875rem', color: '#6b7280' }}>
            {apiStatus === 'connected' ? 'Connected' : 'Offline'}
          </span>
        </div>
      </header>

      {/* Ticker */}
      <div style={{ 
        padding: '0.25rem 1rem', 
        background: '#fafafa', 
        borderBottom: '1px solid #e5e7eb' 
      }}>
        <TickerTape />
      </div>

      {/* Main Content */}
      <div style={{ display: 'flex', flexGrow: 1, overflow: 'hidden' }}>
        {/* Left Sidebar */}
        <aside style={{ 
          width: sidebarCollapsed ? '60px' : '240px', 
          background: '#1f2937', 
          color: 'white', 
          padding: '1rem',
          transition: 'width 0.3s ease',
          overflowY: 'auto',
          display: 'flex',
          flexDirection: 'column'
        }}>
          <button 
            onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
            style={{ 
              background: 'transparent',
              color: '#9ca3af',
              border: 'none',
              cursor: 'pointer',
              alignSelf: 'flex-end',
              fontSize: '1.25rem',
              marginBottom: '1rem'
            }}
          >
            {sidebarCollapsed ? '→' : '←'}
          </button>

          {!sidebarCollapsed && (
            <>
              {/* AI Plugins */}
              <div style={{ marginBottom: '1.5rem' }}>
                <h3 style={{ 
                  fontSize: '0.75rem', 
                  fontWeight: '600',
                  color: '#9ca3af',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '0.5rem'
                }}>
                  AI Agents
                </h3>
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
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      width: '100%',
                      padding: '0.5rem',
                      background: activeAgent === plugin.id ? '#374151' : 'transparent',
                      color: activeAgent === plugin.id ? 'white' : '#d1d5db',
                      border: 'none',
                      borderRadius: '0.375rem',
                      cursor: 'pointer',
                      fontSize: '0.875rem',
                      transition: 'all 0.2s'
                    }}
                  >
                    <span>{plugin.icon}</span>
                    <span>{plugin.name}</span>
                  </button>
                ))}
              </div>

              {/* Knowledge Plugins */}
              <div style={{ marginBottom: '1.5rem' }}>
                <h3 style={{ 
                  fontSize: '0.75rem', 
                  fontWeight: '600',
                  color: '#9ca3af',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '0.5rem'
                }}>
                  Knowledge Base
                </h3>
                {categorizedPlugins.knowledge.map(plugin => (
                  <button
                    key={plugin.id}
                    onClick={() => setModalPlugin(plugin)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      width: '100%',
                      padding: '0.5rem',
                      background: 'transparent',
                      color: '#d1d5db',
                      border: 'none',
                      borderRadius: '0.375rem',
                      cursor: 'pointer',
                      fontSize: '0.875rem',
                      transition: 'all 0.2s'
                    }}
                  >
                    <span>{plugin.icon}</span>
                    <span>{plugin.name}</span>
                  </button>
                ))}
              </div>

              {/* Automation Plugins */}
              <div>
                <h3 style={{ 
                  fontSize: '0.75rem', 
                  fontWeight: '600',
                  color: '#9ca3af',
                  textTransform: 'uppercase',
                  letterSpacing: '0.05em',
                  marginBottom: '0.5rem'
                }}>
                  Automation
                </h3>
                {categorizedPlugins.automation.map(plugin => (
                  <button
                    key={plugin.id}
                    onClick={() => setModalPlugin(plugin)}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      width: '100%',
                      padding: '0.5rem',
                      background: 'transparent',
                      color: '#d1d5db',
                      border: 'none',
                      borderRadius: '0.375rem',
                      cursor: 'pointer',
                      fontSize: '0.875rem',
                      transition: 'all 0.2s'
                    }}
                  >
                    <span>{plugin.icon}</span>
                    <span>{plugin.name}</span>
                  </button>
                ))}
              </div>
            </>
          )}
        </aside>

        {/* Main Chat Area */}
        <main style={{ 
          flexGrow: 1,
          display: 'flex',
          flexDirection: 'column',
          background: 'white'
        }}>
          <div style={{ 
            flexGrow: 1,
            overflowY: 'auto',
            padding: '1.5rem'
          }}>
            <ChatAgent 
              messages={messages}
              isLoading={isLoading}
              activeAgent={activeAgent}
            />
          </div>
        </main>

        {/* Right Sidebar */}
        <aside style={{ 
          width: '280px',
          background: 'white',
          borderLeft: '1px solid #e5e7eb',
          padding: '1rem',
          overflowY: 'auto'
        }}>
          <RightSidebar>
            <div style={{ marginBottom: '1.5rem' }}>
              <FireLaneModal 
                isOpen={showFireLane}
                onClose={() => setShowFireLane(false)}
              />
            </div>
            <MemoryVault />
          </RightSidebar>
        </aside>
      </div>

      {/* Helper Bot Widget */}
      <HelperBotWidget />

      {/* Plugin Login Modal */}
      {modalPlugin && (
        <PluginLoginModal
          plugin={modalPlugin}
          onClose={() => setModalPlugin(null)}
          onSave={(credentials) => handlePluginAuth(modalPlugin, credentials)}
        />
      )}

      {/* Chat Input */}
      <ChatInput 
        onSend={handleSend}
        onLaunchLane={() => setShowFireLane(true)}
        disabled={apiStatus !== 'connected' || isLoading}
      />
    </div>
  );
}