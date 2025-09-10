import React, { useState, useEffect } from 'react';
import './styles.css';
import ModernMessage from './components/ModernMessage';
import FloatingNotification from './components/FloatingNotification';
import FocusedPromptBar from './components/FocusedPromptBar';
import LandingPage from './components/LandingPage';

export default function App() {
  const [apiStatus, setApiStatus] = useState('connecting');
  const [messages, setMessages] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [selectedAI, setSelectedAI] = useState('claude');
  const [aiProviders, setAiProviders] = useState({
    claude: true,
    openai: true,
    catchat: false // Coming soon - will be enabled when CloudBrain is ready
  });
  const [showLanding, setShowLanding] = useState(false); // Changed to false to skip landing page
  const [leftSidebarOpen, setLeftSidebarOpen] = useState(false); // Start collapsed like Claude/OpenAI
  const [rightSidebarOpen, setRightSidebarOpen] = useState(false); // Start collapsed
  const [rightSidebarContent, setRightSidebarContent] = useState('tools'); // tools, firelane
  const [notification, setNotification] = useState(null);
  const [isRecording, setIsRecording] = useState(false);
  const [whisperEnabled, setWhisperEnabled] = useState(false);

  // Check API status
  useEffect(() => {
    const checkAPI = async () => {
      try {
        const response = await fetch('http://localhost:5000/api/health');
        if (response.ok) {
          setApiStatus('connected');
        } else {
          setApiStatus('offline');
        }
      } catch (error) {
        setApiStatus('offline');
      }
    };

    checkAPI();
    const interval = setInterval(checkAPI, 5000);
    return () => clearInterval(interval);
  }, []);

  // Handle AI provider toggles
  const toggleProvider = (provider) => {
    const newProviders = { ...aiProviders, [provider]: !aiProviders[provider] };
    setAiProviders(newProviders);
    
    // Auto-select an active provider if current one is disabled
    if (!newProviders[selectedAI]) {
      if (newProviders.claude) {
        setSelectedAI('claude');
      } else if (newProviders.openai) {
        setSelectedAI('openai');
      }
    }
  };

  // Get current AI mode for display
  const getAIMode = () => {
    const claudeOn = aiProviders.claude;
    const openaiOn = aiProviders.openai;
    const catchatOn = aiProviders.catchat;
    
    if (claudeOn && openaiOn && catchatOn) {
      return 'Full Multi-AI • Auto-Routing';
    } else if (claudeOn && openaiOn) {
      return 'Multi-AI • Auto-Routing';
    } else if (catchatOn && (claudeOn || openaiOn)) {
      return 'CAT CHAT + ' + (claudeOn ? 'Claude' : 'OpenAI');
    } else if (catchatOn) {
      return 'CAT CHAT Only';
    } else if (claudeOn) {
      return 'Claude Only';
    } else if (openaiOn) {
      return 'OpenAI Only';
    } else {
      return 'AI Disabled';
    }
  };

  // Check if any AI is available
  const isAIAvailable = aiProviders.claude || aiProviders.openai || aiProviders.catchat;

  // Handle voice recording
  const handleVoiceRecord = () => {
    if (isRecording) {
      // Stop recording
      setIsRecording(false);
      setNotification({ message: 'Voice recording stopped', type: 'info' });
    } else {
      // Start recording
      if (!whisperEnabled) {
        setNotification({ message: 'Enable Whisper in Chat Controls first', type: 'warning' });
        return;
      }
      setIsRecording(true);
      setNotification({ message: 'Voice recording started...', type: 'info' });
      // TODO: Implement actual voice recording
    }
  };

  // Send message
  const sendMessage = async (messageText) => {
    if (!messageText.trim() || isLoading) return;

    const userMessage = { role: 'user', content: messageText, timestamp: Date.now() };
    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);

    try {
      const response = await fetch('http://localhost:5000/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          message: messageText,
          agent: selectedAI,
          persona_id: 'default',
          user_id: 'default',
          use_memory: true,
          conversation_history: messages
        })
      });

      if (response.ok) {
        const data = await response.json();
        
        // Handle tier-locked responses
        if (data.error === 'tier_locked') {
          const lockMessage = {
            role: 'assistant',
            content: `🔒 ${data.message || 'This feature requires a higher tier'}\n\nAgent: ${data.agent}\nTier required: ${data.tier_required || 'pro'}`,
            timestamp: Date.now(),
            error: true,
            tier_locked: true
          };
          setMessages(prev => [...prev, lockMessage]);
          setNotification({ 
            message: `${data.agent} requires ${data.tier_required || 'pro'} tier`, 
            type: 'warning' 
          });
          return;
        }
        
        // Handle normal responses
        const aiMessage = {
          role: 'assistant',
          content: data.message || data.response || 'I received your message!',
          timestamp: Date.now(),
          agent: data.agent || selectedAI,
          model: data.model_used,
          plugin_used: data.plugin_used,
          enhanced_context_used: data.enhanced_context_used
        };
        setMessages(prev => [...prev, aiMessage]);
        
        // Show success notification with details
        if (data.plugin_used) {
          setNotification({ 
            message: `✅ Response from ${data.agent} plugin (${data.model_used})`, 
            type: 'success' 
          });
        }
      } else {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.message || 'Chat request failed');
      }
    } catch (error) {
    console.error('Chat request failed:', error);
    const errorMessage = {
    role: 'assistant',
    content: `❌ Connection failed. Backend may be offline. Please check:\n\n1. Backend server is running (http://localhost:5000)\n2. Plugin communication is working\n3. API keys are configured\n\nTried to use: ${selectedAI}`,
    timestamp: Date.now(),
      error: true
    };
    setMessages(prev => [...prev, errorMessage]);
    setNotification({ 
    message: `Backend connection failed. Check server status.`, 
      type: 'error' 
      });
    } finally {
      setIsLoading(false);
      }
  };

  const startChat = () => {
    setShowLanding(false);
  };

  const openFirelane = () => {
    setRightSidebarContent('firelane');
    setRightSidebarOpen(true);
  };

  // Show Landing Page
  if (showLanding) {
    return (
      <LandingPage
        onEnterApp={startChat}
        apiStatus={apiStatus}
        selectedAI={selectedAI}
        setSelectedAI={setSelectedAI}
      />
    );
  }

  // Main Chat Interface
  return (
    <div className="chat-app">
      {/* Left Sidebar */}
      <div className={`left-sidebar ${leftSidebarOpen ? 'open' : 'closed'}`}>
        <div className="sidebar-header">
          <div className="logo">
            <span className="logo-icon">🐱</span>
            <span className="logo-text">CAT CHAT</span>
          </div>
          <button 
            className="sidebar-toggle"
            onClick={() => setLeftSidebarOpen(!leftSidebarOpen)}
          >
            {leftSidebarOpen ? '◀' : '▶'}
          </button>
        </div>

        {leftSidebarOpen && (
          <div className="sidebar-content">
            {/* AI System Status */}
            <div className="ai-system-section">
              <div className="system-header">
                <h4>AI System</h4>
                <div className={`connection-status-badge ${apiStatus}`}>
                  <div className={`status-dot ${apiStatus}`}></div>
                  <span className="status-text">
                    {apiStatus === 'connected' ? 'Connected' : apiStatus === 'connecting' ? 'Connecting' : 'Offline'}
                  </span>
                </div>
              </div>
              
              <div className="ai-status-card">
                <div className="system-avatar">🐱</div>
                <div className="system-info">
                  <span className="system-name">CAT CHAT AI</span>
                  <span className={`system-status ${apiStatus}`}>
                    {getAIMode()}
                  </span>
                </div>
                <div className="ai-toggle-container">
                  <div className="ai-providers">
                    <div className="provider-group">
                      <div className={`provider-icon ${aiProviders.claude ? 'active' : 'inactive'}`} title="Claude AI">
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
                          <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z"/>
                        </svg>
                      </div>
                      <div className="provider-toggle">
                        <input 
                          type="checkbox" 
                          id="claude-toggle" 
                          checked={aiProviders.claude}
                          onChange={() => toggleProvider('claude')}
                        />
                        <label htmlFor="claude-toggle" className="toggle-label"></label>
                      </div>
                      <span className="provider-name">Claude</span>
                    </div>
                    
                    <div className="provider-separator"></div>
                    
                    <div className="provider-group">
                      <div className={`provider-icon ${aiProviders.openai ? 'active' : 'inactive'}`} title="OpenAI GPT">
                        <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
                          <path d="M22.2819 9.8211a5.9847 5.9847 0 0 0-.5157-4.9108 6.0462 6.0462 0 0 0-6.5098-2.9A6.0651 6.0651 0 0 0 4.9807 4.1818a5.9847 5.9847 0 0 0-3.9977 2.9 6.0462 6.0462 0 0 0 .7427 7.0966 5.98 5.98 0 0 0 .511 4.9107 6.051 6.051 0 0 0 6.5146 2.9001A5.9847 5.9847 0 0 0 13.2599 24a6.0557 6.0557 0 0 0 5.7718-4.2058 5.9894 5.9894 0 0 0 3.9977-2.9001 6.0557 6.0557 0 0 0-.7475-7.0729zm-9.022 12.6081a4.4755 4.4755 0 0 1-2.8764-1.0408l.1419-.0804 4.7783-2.7582a.7948.7948 0 0 0 .3927-.6813v-6.7369l2.02 1.1686a.071.071 0 0 1 .038.052v5.5826a4.504 4.504 0 0 1-4.4945 4.4944zm-9.6607-4.1254a4.4708 4.4708 0 0 1-.5346-3.0137l.142.0852 4.783 2.7582a.7712.7712 0 0 0 .7806 0l5.8428-3.3685v2.3324a.0804.0804 0 0 1-.0332.0615L9.74 19.9502a4.4992 4.4992 0 0 1-6.1408-1.6464zM2.3408 7.8956a4.485 4.485 0 0 1 2.3655-1.9728V11.6a.7664.7664 0 0 0 .3879.6765l5.8144 3.3543-2.0201 1.1685a.0757.0757 0 0 1-.071 0l-4.8303-2.7865A4.504 4.504 0 0 1 2.3408 7.872zm16.5963 3.8558L13.1038 8.364 15.1192 7.2a.0757.0757 0 0 1 .071 0l4.8303 2.7913a4.4944 4.4944 0 0 1-.6765 8.1042v-5.6772a.79.79 0 0 0-.407-.667zm2.0107-3.0231l-.142-.0852-4.7735-2.7818a.7759.7759 0 0 0-.7854 0L9.409 9.2297V6.8974a.0662.0662 0 0 1 .0284-.0615l4.8303-2.7866a4.4992 4.4992 0 0 1 6.6802 4.66zM8.3065 12.863l-2.02-1.1638a.0804.0804 0 0 1-.038-.0567V6.0742a4.4992 4.4992 0 0 1 7.3757-3.4537l-.142.0805L8.704 5.459a.7948.7948 0 0 0-.3927.6813zm1.0976-2.3654l2.602-1.4998 2.6069 1.4998v2.9994l-2.5974 1.4997-2.6067-1.4997Z"/>
                        </svg>
                      </div>
                      <div className="provider-toggle">
                        <input 
                          type="checkbox" 
                          id="openai-toggle" 
                          checked={aiProviders.openai}
                          onChange={() => toggleProvider('openai')}
                        />
                        <label htmlFor="openai-toggle" className="toggle-label"></label>
                      </div>
                      <span className="provider-name">OpenAI</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Quick Controls */}
            <div className="ui-controls-section">
              <h4>Quick Controls</h4>
              <div className="control-list">
                {/* GitHub Plugin */}
                <div className="control-item clickable" onClick={() => {
                  setNotification({ message: 'GitHub plugin activated!', type: 'info' });
                  console.log('GitHub plugin clicked');
                }}>
                  <span className="control-icon">🐙</span>
                  <div className="control-info">
                    <span className="control-name">GitHub</span>
                    <span className="control-desc">Push files & projects</span>
                  </div>
                  <button className="control-btn">Connect</button>
                </div>
                
                {/* Themes */}
                <div className="control-item clickable" onClick={() => {
                  setNotification({ message: 'Theme selector opened!', type: 'info' });
                  console.log('Open theme selector');
                }}>
                  <span className="control-icon">🎨</span>
                  <div className="control-info">
                    <span className="control-name">Themes</span>
                    <span className="control-desc">60+ visual themes</span>
                  </div>
                  <button className="control-btn">Choose</button>
                </div>
                
                {/* Settings */}
                <div className="control-item clickable" onClick={() => {
                  setNotification({ message: 'Settings panel opened!', type: 'info' });
                  console.log('Open settings');
                }}>
                  <span className="control-icon">⚙️</span>
                  <div className="control-info">
                    <span className="control-name">Settings</span>
                    <span className="control-desc">System preferences</span>
                  </div>
                  <button className="control-btn">Open</button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Main Chat Area */}
      <div className="main-chat">
        {/* Chat Header with Sidebar Toggles */}
        <div className="chat-header">
          <div className="chat-controls">
            <button 
              className="sidebar-toggle-btn"
              onClick={() => setLeftSidebarOpen(!leftSidebarOpen)}
              title="Toggle AI Plugins"
            >
              ☰
            </button>
            <div className="current-ai-indicator">
              <div className="ai-avatar">
                🐱
              </div>
              <div className="ai-info">
                <span className="ai-name">CAT CHAT</span>
                <span className={`ai-status ${apiStatus}`}>
                  {apiStatus === 'connected' ? 
                    `🟢 ${getAIMode()}` : 
                    '🟡 Connecting...'}
                </span>
              </div>
            </div>
          </div>
          
          <div className="header-actions">
            <button 
              className="sidebar-toggle-btn"
              onClick={() => setRightSidebarOpen(!rightSidebarOpen)}
              title="Toggle Tools"
            >
              🛠️
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="messages-area">
          {messages.length === 0 && (
            <div className="welcome-screen">
              <div className="welcome-avatar">
                🐱
              </div>
              <h3>Hello! I'm CAT CHAT</h3>
              <p>I'm your AI assistant powered by the latest language models. I can help with questions, creative projects, coding, analysis, and more. What would you like to explore?</p>
              
              <div className="example-prompts">
                <button 
                  className="example-prompt"
                  onClick={() => sendMessage("Help me write a professional email")}
                >
                  📧 Write a professional email
                </button>
                <button 
                  className="example-prompt"
                  onClick={() => sendMessage("Explain a complex topic simply")}
                >
                  🎓 Explain complex topics
                </button>
                <button 
                  className="example-prompt"
                  onClick={() => sendMessage("Help me debug some code")}
                >
                  💻 Debug and write code
                </button>
                <button 
                  className="example-prompt"
                  onClick={() => sendMessage("Plan a creative project")}
                >
                  🎨 Creative brainstorming
                </button>
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <ModernMessage
              key={index}
              message={message}
              isUser={message.role === 'user'}
              aiAgent={message.agent || selectedAI}
              onCopy={(msg) => {
                setNotification({ message: 'Message copied to clipboard!', type: 'success' });
          }}
          onRegenerate={(msg) => {
            setNotification({ message: 'Regenerating response...', type: 'info' });
            console.log('Regenerate message:', msg.content);
          }}
            />
          ))}

          {isLoading && (
            <ModernMessage
              message={{
                content: `${selectedAI === 'claude' ? 'Claude is thinking...' : 'OpenAI is generating...'} 🤔`,
                timestamp: Date.now()
              }}
              isUser={false}
              aiAgent={selectedAI}
            />
          )}
        </div>

        {/* Focused Prompt Bar */}
        <FocusedPromptBar
          onSend={sendMessage}
          disabled={apiStatus !== 'connected' || !isAIAvailable}
          isLoading={isLoading}
          placeholder="Message CAT CHAT..."
          onAttachment={(files) => {
            setNotification({ message: `${files.length} file(s) attached successfully!`, type: 'success' });
            console.log('Files attached:', files);
          }}
          onFirelane={() => {
            setNotification({ message: 'Firelane activated!', type: 'info' });
            setRightSidebarContent('firelane');
            setRightSidebarOpen(true);
          }}
          onVoiceRecord={handleVoiceRecord}
          isRecording={isRecording}
        />
      </div>

      {/* Right Sidebar */}
      <div className={`right-sidebar ${rightSidebarOpen ? '' : 'hidden'}`}>
        <div className="sidebar-header">
          {rightSidebarOpen ? (
            <>
              <h3>
                {rightSidebarContent === 'firelane' ? '🔥 Firelane Designer' : '🛠️ AI Tools'}
              </h3>
              <button 
                className="close-btn"
                onClick={() => setRightSidebarOpen(false)}
                title="Collapse Sidebar"
              >
                ✕
              </button>
            </>
          ) : (
            <button 
              className="sidebar-toggle"
              onClick={() => setRightSidebarOpen(true)}
              title="Expand Tools"
            >
              🛠️
            </button>
          )}
        </div>
          {rightSidebarOpen && (
            <div className="sidebar-content">
              {rightSidebarContent === 'firelane' ? (
              <div className="firelane-status-panel">
                <div className="status-section">
                  <h4>🔥 Active Firelanes</h4>
                  <div className="firelane-list">
                    <div className="firelane-item running">
                      <div className="firelane-info">
                        <span className="firelane-name">Data Processor</span>
                        <span className="firelane-status">Running</span>
                      </div>
                      <div className="firelane-controls">
                        <button className="firelane-btn stop">Stop</button>
                      </div>
                    </div>
                    
                    <div className="firelane-item idle">
                      <div className="firelane-info">
                        <span className="firelane-name">Email Bot</span>
                        <span className="firelane-status">Idle</span>
                      </div>
                      <div className="firelane-controls">
                        <button className="firelane-btn start">Start</button>
                      </div>
                    </div>
                  </div>
                  
                  <button className="add-firelane-btn">+ Create New Firelane</button>
                </div>
                
                <div className="status-section">
                  <h4>📊 System Metrics</h4>
                  <div className="metrics-grid">
                    <div className="metric-card">
                      <span className="metric-label">Memory Usage</span>
                      <span className="metric-value">2.1GB</span>
                      <div className="metric-bar">
                        <div className="metric-fill" style={{ width: '65%' }}></div>
                      </div>
                    </div>
                    
                    <div className="metric-card">
                      <span className="metric-label">Active Conversations</span>
                      <span className="metric-value">{messages.length}</span>
                    </div>
                    
                    <div className="metric-card">
                      <span className="metric-label">API Calls Today</span>
                      <span className="metric-value">127</span>
                    </div>
                    
                    <div className="metric-card">
                      <span className="metric-label">Uptime</span>
                      <span className="metric-value">2h 34m</span>
                    </div>
                  </div>
                </div>
                
                <div className="status-section">
                  <h4>📝 Recent Activity</h4>
                  <div className="activity-log">
                    <div className="activity-item">
                      <span className="activity-time">2:34 PM</span>
                      <span className="activity-desc">Claude response generated</span>
                    </div>
                    <div className="activity-item">
                      <span className="activity-time">2:33 PM</span>
                      <span className="activity-desc">User message received</span>
                    </div>
                    <div className="activity-item">
                      <span className="activity-time">2:30 PM</span>
                      <span className="activity-desc">Firelane "Data Processor" started</span>
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <div className="tools-panel">
                <div className="tool-category">
                  <h4>🎨 Creative Tools</h4>
                  <button className="tool-btn">Image Generation</button>
                  <button className="tool-btn">Video Creation</button>
                  <button className="tool-btn">Content Writing</button>
                </div>
                
                <div className="tool-category">
                  <h4>💻 Developer Tools</h4>
                  <button className="tool-btn">Code Review</button>
                  <button className="tool-btn">Bug Finder</button>
                  <button className="tool-btn">Documentation</button>
                </div>
                
                <div className="tool-category">
                  <h4>📊 Analysis Tools</h4>
                  <button className="tool-btn">Data Analysis</button>
                  <button className="tool-btn">Report Generation</button>
                  <button className="tool-btn">Insights</button>
                </div>
              </div>
            )}
            </div>
          )}
        </div>
      
      {/* Floating Notification */}
      {notification && (
        <FloatingNotification
          message={notification.message}
          type={notification.type}
          onClose={() => setNotification(null)}
        />
      )}
    </div>
  );
}
