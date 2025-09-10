import React, { useState, useRef, useEffect } from 'react';
import './EnhancedChatInput.css';
// import StatusIndicator from './StatusIndicator';

export default function EnhancedChatInput({ 
  onSend, 
  disabled = false, 
  isLoading = false,
  placeholder = "Message CAT CHAT...",
  currentAI = 'claude',
  onAttachment = null,
  onVoiceToggle = null,
  voiceRecording = false,
  connectionStatus = 'connected'
}) {
  const [input, setInput] = useState('');
  const [isExpanded, setIsExpanded] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const textareaRef = useRef(null);
  const fileInputRef = useRef(null);

  // Auto-resize textarea like Claude
  useEffect(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      const newHeight = Math.min(textarea.scrollHeight, 200); // Max height of 200px
      textarea.style.height = newHeight + 'px';
      
      // Expand container if content is significant
      setIsExpanded(newHeight > 50 || input.length > 50);
    }
  }, [input]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !disabled && !isLoading) {
      onSend(input.trim());
      setInput('');
      setIsExpanded(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleAttachmentClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files);
    if (files.length > 0 && onAttachment) {
      onAttachment(files);
    }
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setDragOver(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const files = Array.from(e.dataTransfer.files);
    if (files.length > 0 && onAttachment) {
      onAttachment(files);
    }
  };

  // Simple status indicator component
  const SimpleStatusIndicator = ({ status }) => {
    const getStatusInfo = () => {
      switch (status) {
        case 'connected':
          return { icon: '●', text: 'Connected', color: '#10b981' };
        case 'connecting':
          return { icon: '◐', text: 'Connecting...', color: '#f59e0b' };
        case 'offline':
          return { icon: '○', text: 'Offline', color: '#ef4444' };
        default:
          return { icon: '?', text: 'Unknown', color: '#6b7280' };
      }
    };
  
    const statusInfo = getStatusInfo();
  
    return (
      <div style={{ 
        display: 'flex', 
        alignItems: 'center', 
        gap: '6px', 
        fontSize: '12px', 
        fontWeight: '500',
        padding: '4px 8px',
        borderRadius: '12px',
        background: 'rgba(0, 0, 0, 0.05)',
        color: statusInfo.color
      }}>
        <span style={{ fontSize: '8px', lineHeight: '1' }}>{statusInfo.icon}</span>
        <span style={{ whiteSpace: 'nowrap' }}>{statusInfo.text}</span>
      </div>
    );
  };

  return (
    <div className="enhanced-chat-input-container">
      {/* Drag overlay */}
      {dragOver && (
        <div className="drag-overlay">
          <div className="drag-content">
            <div className="drag-icon">📁</div>
            <p>Drop files to attach</p>
          </div>
        </div>
      )}

      <div 
        className={`enhanced-chat-input ${isExpanded ? 'expanded' : ''} ${disabled ? 'disabled' : ''} ${dragOver ? 'drag-over' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <div className="input-wrapper">
          {/* Plus button (Claude-style) */}
          <button 
            className="attachment-btn"
            onClick={handleAttachmentClick}
            disabled={disabled}
            title="Attach files"
            type="button"
          >
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="12" y1="5" x2="12" y2="19"></line>
              <line x1="5" y1="12" x2="19" y2="12"></line>
            </svg>
          </button>

          {/* Main input area */}
          <div className="textarea-container">
            <textarea
              ref={textareaRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={placeholder}
              disabled={disabled || isLoading}
              rows={1}
              className="main-textarea"
            />
            
            {/* Character count for long messages */}
            {input.length > 500 && (
              <div className="char-count">
                {input.length}/4000
              </div>
            )}
          </div>

          {/* Right side controls */}
          <div className="input-controls">
            {/* Voice button (OpenAI-style placement) */}
            {onVoiceToggle && (
              <button 
                className={`voice-btn ${voiceRecording ? 'recording' : ''}`}
                onClick={onVoiceToggle}
                disabled={disabled}
                title={voiceRecording ? 'Stop recording' : 'Start voice input'}
                type="button"
              >
                {voiceRecording ? (
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                    <rect x="6" y="6" width="12" height="12" rx="2"/>
                  </svg>
                ) : (
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                    <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
                    <line x1="12" y1="19" x2="12" y2="23"></line>
                    <line x1="8" y1="23" x2="16" y2="23"></line>
                  </svg>
                )}
              </button>
            )}

            {/* Send button */}
            <button 
              className={`send-btn ${input.trim() && !disabled && !isLoading ? 'active' : ''}`}
              onClick={handleSubmit}
              disabled={!input.trim() || disabled || isLoading}
              title="Send message"
              type="submit"
            >
              {isLoading ? (
                <div className="loading-spinner">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <circle cx="12" cy="12" r="10"/>
                    <path d="M12 6v6l4 2"/>
                  </svg>
                </div>
              ) : (
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <line x1="22" y1="2" x2="11" y2="13"></line>
                  <polygon points="22,2 15,22 11,13 2,9 22,2"></polygon>
                </svg>
              )}
            </button>
          </div>
        </div>

        {/* Enhanced features bar (when expanded) */}
        {isExpanded && (
          <div className="features-bar">
            <div className="left-side">
              <div className="feature-hints">
                <span className="hint">Press Enter to send, Shift+Enter for new line</span>
              </div>
              <SimpleStatusIndicator status={connectionStatus} />
            </div>
            
            <div className="quick-actions">
              <button 
                className="quick-action"
                onClick={() => setInput(input + '\n\n---\n\n')}
                title="Add separator"
              >
                📝 Format
              </button>
              
              <button 
                className="quick-action"
                onClick={() => setInput('```\n' + input + '\n```')}
                title="Wrap in code block"
                disabled={!input.trim()}
              >
                💻 Code
              </button>
              
              <button 
                className="quick-action"
                onClick={() => setInput('')}
                title="Clear input"
                disabled={!input.trim()}
              >
                🗑️ Clear
              </button>
            </div>
          </div>
        )}

        {/* Voice recording indicator */}
        {voiceRecording && (
          <div className="voice-recording-indicator">
            <div className="recording-animation">
              <div className="pulse-dot"></div>
              <span>Recording... Speak clearly</span>
            </div>
            <button 
              className="stop-recording"
              onClick={onVoiceToggle}
            >
              Stop
            </button>
          </div>
        )}
      </div>

      {/* Hidden file input */}
      <input
        ref={fileInputRef}
        type="file"
        multiple
        accept="image/*,audio/*,video/*,.pdf,.txt,.doc,.docx,.csv,.json"
        onChange={handleFileChange}
        style={{ display: 'none' }}
      />
    </div>
  );
}
