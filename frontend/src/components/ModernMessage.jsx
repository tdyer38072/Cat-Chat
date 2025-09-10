import React, { useState } from 'react';
import './ModernMessage.css';
// import TypingIndicator from './TypingIndicator';

export default function ModernMessage({ 
  message, 
  isUser = false, 
  aiAgent = 'claude',
  onCopy = null,
  onRegenerate = null,
  isLoading = false
}) {
  const [showActions, setShowActions] = useState(false);
  const [copied, setCopied] = useState(false);

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString('en-US', {
      hour: '2-digit',
      minute: '2-digit',
      hour12: false
    });
  };

  const handleCopy = async () => {
    if (navigator.clipboard && message.content) {
      try {
        await navigator.clipboard.writeText(message.content);
        setCopied(true);
        setTimeout(() => setCopied(false), 2000);
        if (onCopy) onCopy(message);
      } catch (err) {
        console.error('Failed to copy:', err);
      }
    }
  };

  const getAvatarInfo = () => {
    if (isUser) {
      return {
        emoji: '👤',
        label: 'You',
        bgColor: '#3b82f6'
      };
    }
    
    switch (aiAgent) {
      case 'claude':
        return {
          emoji: '🧠',
          label: 'Claude',
          bgColor: '#f97316'
        };
      case 'openai':
      default:
        return {
          emoji: '🤖',
          label: 'OpenAI',
          bgColor: '#10b981'
        };
    }
  };

  const avatarInfo = getAvatarInfo();
  const isThinking = message.content && (message.content.includes('thinking') || message.content.includes('generating'));

  // Simple typing indicator component
  const SimpleTypingIndicator = () => (
    <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#6b7280' }}>
      <div style={{ display: 'flex', gap: '4px' }}>
        <span style={{ 
          width: '6px', 
          height: '6px', 
          background: '#9ca3af', 
          borderRadius: '50%',
          animation: 'bounce 1.4s infinite ease-in-out'
        }}></span>
        <span style={{ 
          width: '6px', 
          height: '6px', 
          background: '#9ca3af', 
          borderRadius: '50%',
          animation: 'bounce 1.4s infinite ease-in-out',
          animationDelay: '-0.16s'
        }}></span>
        <span style={{ 
          width: '6px', 
          height: '6px', 
          background: '#9ca3af', 
          borderRadius: '50%',
          animation: 'bounce 1.4s infinite ease-in-out',
          animationDelay: '-0.32s'
        }}></span>
      </div>
      <span>{avatarInfo.label} is typing...</span>
    </div>
  );

  return (
    <div 
      className={`modern-message ${isUser ? 'user-message' : 'ai-message'} ${message.error ? 'error-message' : ''} ${isLoading ? 'loading' : ''}`}
      onMouseEnter={() => setShowActions(true)}
      onMouseLeave={() => setShowActions(false)}
    >
      {/* Avatar */}
      <div 
        className="message-avatar"
        style={{ backgroundColor: avatarInfo.bgColor }}
      >
        <span className="avatar-emoji">{avatarInfo.emoji}</span>
      </div>

      {/* Content */}
      <div className="message-content">
        <div className="message-header">
          <span className="sender-name">{avatarInfo.label}</span>
          <span className="message-timestamp">{formatTimestamp(message.timestamp)}</span>
        </div>
        
        <div className="message-text">
          {isThinking ? (
            <SimpleTypingIndicator />
          ) : (
            message.content
          )}
        </div>

        {/* Action buttons */}
        {(showActions || copied) && !isUser && !isThinking && (
          <div className="message-actions">
            <button 
              className={`action-btn copy-btn ${copied ? 'copied' : ''}`}
              onClick={handleCopy}
              title={copied ? 'Copied!' : 'Copy message'}
            >
              {copied ? (
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="20,6 9,17 4,12"></polyline>
                </svg>
              ) : (
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                  <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
                </svg>
              )}
            </button>
            
            {onRegenerate && (
              <button 
                className="action-btn regenerate-btn"
                onClick={() => onRegenerate(message)}
                title="Regenerate response"
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <polyline points="23,4 23,10 17,10"></polyline>
                  <polyline points="1,20 1,14 7,14"></polyline>
                  <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10m22 4l-4.64 4.36A9 9 0 0 1 3.51 15"></path>
                </svg>
              </button>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
