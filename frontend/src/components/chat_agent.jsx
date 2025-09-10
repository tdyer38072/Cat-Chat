// [CLAUDE ENHANCEMENT] - Complete rewrite with proper message handling and API integration
import React, { useEffect, useRef } from 'react';
import { PLUGIN_CONFIG } from '../config.js';

export default function ChatAgent({ messages = [], isLoading = false, activeAgent = 'openai' }) {
  const messagesEndRef = useRef(null);
  
  // [CLAUDE ENHANCEMENT] - Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  // [CLAUDE ENHANCEMENT] - Format timestamp
  const formatTime = (timestamp) => {
    if (!timestamp) return '';
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { 
      hour: 'numeric', 
      minute: '2-digit',
      hour12: true 
    });
  };

  // [CLAUDE ENHANCEMENT] - Get agent config
  const agentConfig = PLUGIN_CONFIG[activeAgent] || { name: 'Unknown', icon: '❓' };

  // [CLAUDE ENHANCEMENT] - Empty state
  if (messages.length === 0) {
    return (
      <div style={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        height: '100%',
        color: '#9ca3af',
        textAlign: 'center',
        padding: '2rem'
      }}>
        <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>
          {agentConfig.icon}
        </div>
        <h2 style={{ fontSize: '1.5rem', fontWeight: '600', color: '#374151', marginBottom: '0.5rem' }}>
          Welcome to CAT CHAT
        </h2>
        <p style={{ fontSize: '0.875rem', maxWidth: '24rem' }}>
          Start a conversation with {agentConfig.name}. Type a message below to begin.
        </p>
      </div>
    );
  }

  return (
    <div style={{ 
      display: 'flex', 
      flexDirection: 'column', 
      gap: '1rem',
      maxWidth: '48rem',
      margin: '0 auto',
      width: '100%'
    }}>
      {messages.map((message, index) => (
        <div
          key={index}
          style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: message.role === 'user' ? 'flex-end' : 'flex-start',
            animation: 'fadeIn 0.3s ease-in'
          }}
        >
          {/* [CLAUDE ENHANCEMENT] - Message metadata */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            marginBottom: '0.25rem',
            fontSize: '0.75rem',
            color: '#6b7280'
          }}>
            {message.role === 'assistant' && (
              <>
                <span>{agentConfig.icon}</span>
                <span>{agentConfig.name}</span>
              </>
            )}
            {message.role === 'user' && <span>You</span>}
            {message.timestamp && (
              <>
                <span>•</span>
                <span>{formatTime(message.timestamp)}</span>
              </>
            )}
          </div>

          {/* [CLAUDE ENHANCEMENT] - Message bubble */}
          <div
            style={{
              background: message.role === 'user' 
                ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
                : message.error 
                  ? '#fee2e2'
                  : '#f3f4f6',
              color: message.role === 'user' 
                ? 'white' 
                : message.error
                  ? '#991b1b'
                  : '#111827',
              padding: '0.75rem 1rem',
              borderRadius: '0.75rem',
              maxWidth: '70%',
              fontSize: '0.875rem',
              lineHeight: '1.5',
              whiteSpace: 'pre-wrap',
              wordBreak: 'break-word',
              boxShadow: message.role === 'user' 
                ? '0 2px 4px rgba(0,0,0,0.1)' 
                : 'none',
              border: message.role === 'assistant' && !message.error
                ? '1px solid #e5e7eb'
                : 'none'
            }}
          >
            {/* [CLAUDE ENHANCEMENT] - Error icon for error messages */}
            {message.error && (
              <span style={{ marginRight: '0.5rem' }}>⚠️</span>
            )}
            {message.content}
          </div>
        </div>
      ))}

      {/* [CLAUDE ENHANCEMENT] - Loading indicator */}
      {isLoading && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
            color: '#6b7280',
            fontSize: '0.875rem',
            padding: '0.5rem'
          }}
        >
          <div style={{ display: 'flex', gap: '0.25rem' }}>
            <span style={{ 
              animation: 'bounce 1.4s infinite',
              animationDelay: '0s'
            }}>●</span>
            <span style={{ 
              animation: 'bounce 1.4s infinite',
              animationDelay: '0.2s'
            }}>●</span>
            <span style={{ 
              animation: 'bounce 1.4s infinite',
              animationDelay: '0.4s'
            }}>●</span>
          </div>
          <span>{agentConfig.name} is thinking...</span>
        </div>
      )}

      {/* [CLAUDE ENHANCEMENT] - Scroll anchor */}
      <div ref={messagesEndRef} />

      {/* [CLAUDE ENHANCEMENT] - CSS animations */}
      <style>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
        
        @keyframes bounce {
          0%, 60%, 100% {
            transform: translateY(0);
            opacity: 0.4;
          }
          30% {
            transform: translateY(-10px);
            opacity: 1;
          }
        }
      `}</style>
    </div>
  );
}