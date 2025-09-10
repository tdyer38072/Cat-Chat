import React, { useEffect, useRef } from 'react';
import ChatBubble from './ChatBubble.jsx';
import { useApp } from '../App.jsx';

export default function ChatAgent({ 
  messages = [], 
  isLoading = false, 
  activeAgent = 'claude',
  currentMode = 'chat'
}) {
  const messagesEndRef = useRef(null);
  const { featuresAvailable } = useApp();

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Welcome message based on current mode
  const getWelcomeMessage = () => {
    const agentName = activeAgent === 'openai' ? 'OpenAI Assistant' : 
                     activeAgent === 'claude' ? 'Claude' : 'CAT CHAT AI';

    switch (currentMode) {
      case 'voice':
        return {
          role: 'assistant',
          content: `🎤 Welcome to Voice Mode! I'm ${agentName}, ready for voice conversations. You can speak to me using the microphone button, or type messages that I'll read aloud. What would you like to talk about?`,
          timestamp: Date.now(),
          mode: 'voice'
        };
      case 'code':
        return {
          role: 'assistant',
          content: `💻 Welcome to Code Mode! I'm ${agentName}, your coding assistant. I can help you:\n\n• Write and debug code\n• Explain programming concepts\n• Execute Python, JavaScript, and other languages\n• Review and optimize your code\n\nWhat coding challenge can I help you with today?`,
          timestamp: Date.now(),
          mode: 'code'
        };
      case 'multimodal':
        return {
          role: 'assistant',
          content: `🎨 Welcome to Visual Mode! I'm ${agentName}, ready to help with visual content. I can:\n\n• Generate images from descriptions\n• Analyze uploaded images\n• Create videos and visual content\n• Help with design and visual projects\n\nWhat visual content would you like to create or analyze?`,
          timestamp: Date.now(),
          mode: 'multimodal'
        };
      default:
        return {
          role: 'assistant',
          content: `👋 Hello! I'm ${agentName}, your AI assistant. I'm here to help you with questions, tasks, and conversations. \n\n${featuresAvailable.firelaneBuilder ? '🔥 Try the Workflow Builder for automation\n' : ''}${featuresAvailable.voiceConversations ? '🎤 Switch to Voice Mode for spoken conversations\n' : ''}${featuresAvailable.multiModalAI ? '🎨 Use Visual Mode for images and videos\n' : ''}${featuresAvailable.codeExecution ? '💻 Try Code Mode for programming help\n' : ''}\nHow can I assist you today?`,
          timestamp: Date.now(),
          mode: 'chat'
        };
    }
  };

  // Show welcome message if no messages exist
  const displayMessages = messages.length === 0 ? [getWelcomeMessage()] : messages;

  // Render feature showcase for empty state
  const renderFeatureShowcase = () => (
    <div className="text-center py-8 px-4">
      <div className="max-w-2xl mx-auto">
        <div className="grid md:grid-cols-2 gap-6 mt-8">
          {/* Available Features */}
          <div className="space-y-4">
            <h3 className="font-semibold text-gray-900 mb-4">🚀 Available Features</h3>
            
            {featuresAvailable.comprehensiveBots && (
              <div className="p-4 bg-primary-50 rounded-lg border border-primary-200">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-2xl">🤖</span>
                  <h4 className="font-medium text-primary-800">20+ AI Bots</h4>
                </div>
                <p className="text-sm text-primary-600">
                  Specialized bots for security, media, legal, commerce, and more
                </p>
              </div>
            )}
            
            {featuresAvailable.firelaneBuilder && (
              <div className="p-4 bg-orange-50 rounded-lg border border-orange-200">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-2xl">🔥</span>
                  <h4 className="font-medium text-orange-800">Visual Workflows</h4>
                </div>
                <p className="text-sm text-orange-600">
                  Drag-and-drop automation with 70+ plugin integrations
                </p>
              </div>
            )}
            
            {featuresAvailable.multiModalAI && (
              <div className="p-4 bg-purple-50 rounded-lg border border-purple-200">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-2xl">🎨</span>
                  <h4 className="font-medium text-purple-800">Multi-Modal AI</h4>
                </div>
                <p className="text-sm text-purple-600">
                  Image generation, video creation, and visual analysis
                </p>
              </div>
            )}
            
            {featuresAvailable.voiceConversations && (
              <div className="p-4 bg-green-50 rounded-lg border border-green-200">
                <div className="flex items-center gap-3 mb-2">
                  <span className="text-2xl">🎤</span>
                  <h4 className="font-medium text-green-800">Voice Conversations</h4>
                </div>
                <p className="text-sm text-green-600">
                  Natural voice interactions with built-in speech synthesis
                </p>
              </div>
            )}
          </div>

          {/* Quick Examples */}
          <div className="space-y-4">
            <h3 className="font-semibold text-gray-900 mb-4">💡 Try These Examples</h3>
            
            <div className="space-y-3 text-left">
              <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:bg-gray-100 cursor-pointer transition-colors">
                <p className="text-sm font-medium text-gray-800">"Help me write a professional email"</p>
                <p className="text-xs text-gray-500">Communication assistance</p>
              </div>
              
              {featuresAvailable.codeExecution && (
                <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:bg-gray-100 cursor-pointer transition-colors">
                  <p className="text-sm font-medium text-gray-800">"Write a Python script to organize my files"</p>
                  <p className="text-xs text-gray-500">Code generation and execution</p>
                </div>
              )}
              
              {featuresAvailable.multiModalAI && (
                <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:bg-gray-100 cursor-pointer transition-colors">
                  <p className="text-sm font-medium text-gray-800">"Generate a logo for my startup"</p>
                  <p className="text-xs text-gray-500">Image generation</p>
                </div>
              )}
              
              {featuresAvailable.firelaneBuilder && (
                <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:bg-gray-100 cursor-pointer transition-colors">
                  <p className="text-sm font-medium text-gray-800">"Create an automation workflow"</p>
                  <p className="text-xs text-gray-500">Visual workflow builder</p>
                </div>
              )}
              
              <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:bg-gray-100 cursor-pointer transition-colors">
                <p className="text-sm font-medium text-gray-800">"Explain quantum computing in simple terms"</p>
                <p className="text-xs text-gray-500">Knowledge and education</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );

  return (
    <div className="flex flex-col h-full">
      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto">
        {/* Feature showcase for first visit */}
        {messages.length === 0 && renderFeatureShowcase()}
        
        {/* Messages */}
        <div className="space-y-4 p-4">
          {displayMessages.map((message, index) => (
            <ChatBubble
              key={index}
              message={message}
              isUser={message.role === 'user'}
              activeAgent={activeAgent}
              currentMode={currentMode}
              showMode={message.mode && message.mode !== currentMode}
            />
          ))}
          
          {/* Loading indicator */}
          {isLoading && (
            <div className="flex justify-start">
              <div className="max-w-md">
                <div className="flex items-center gap-3 p-4 bg-gray-100 rounded-lg">
                  <div className="flex items-center gap-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse"></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: '0.2s' }}></div>
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-pulse" style={{ animationDelay: '0.4s' }}></div>
                  </div>
                  <span className="text-sm text-gray-600">
                    {currentMode === 'voice' && 'Processing voice...'}
                    {currentMode === 'code' && 'Executing code...'}
                    {currentMode === 'multimodal' && 'Generating visual content...'}
                    {currentMode === 'chat' && 'Thinking...'}
                  </span>
                </div>
              </div>
            </div>
          )}
          
          {/* Scroll anchor */}
          <div ref={messagesEndRef} />
        </div>
      </div>
    </div>
  );
}