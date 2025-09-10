import React, { useState, useRef, useEffect } from 'react';

export default function FocusedPromptBar({ 
  onSend, 
  disabled = false, 
  isLoading = false,
  placeholder = "Message...",
  onAttachment = null,
  onFirelane = null,
  onVoiceRecord = null,
  isRecording = false
}) {
  const [input, setInput] = useState('');
  const textareaRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    const textarea = textareaRef.current;
    if (textarea) {
      textarea.style.height = 'auto';
      const newHeight = Math.min(textarea.scrollHeight, 200);
      textarea.style.height = newHeight + 'px';
    }
  }, [input]);

  const handleSubmit = () => {
    if (input.trim() && !disabled && !isLoading) {
      onSend(input.trim());
      setInput('');
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  const handlePlusClick = () => {
    fileInputRef.current?.click();
  };

  const handleFileChange = (e) => {
    const files = Array.from(e.target.files);
    if (files.length > 0 && onAttachment) {
      onAttachment(files);
    }
  };

  const handleVoiceClick = () => {
    if (onVoiceRecord) {
      onVoiceRecord();
    }
  };

  const handleFirelaneClick = () => {
    if (onFirelane) {
      onFirelane();
    }
  };

  const promptBarStyle = {
    padding: '20px 24px',
    background: 'white',
    borderTop: '1px solid #e5e7eb'
  };

  const containerStyle = {
    maxWidth: '800px',
    margin: '0 auto',
    display: 'flex',
    alignItems: 'flex-end',
    gap: '8px',
    background: 'white',
    border: '2px solid #e5e7eb',
    borderRadius: '24px',
    padding: '8px 12px',
    transition: 'all 0.2s ease',
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.04)'
  };

  const buttonStyle = {
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    width: '32px',
    height: '32px',
    border: 'none',
    background: 'transparent',
    color: '#6b7280',
    cursor: 'pointer',
    borderRadius: '8px',
    transition: 'all 0.15s ease',
    flexShrink: 0
  };

  const textareaStyle = {
    width: '100%',
    border: 'none',
    outline: 'none',
    resize: 'none',
    background: 'transparent',
    fontSize: '16px',
    lineHeight: '1.5',
    color: '#1f2937',
    fontFamily: 'inherit',
    minHeight: '24px',
    maxHeight: '200px',
    padding: '4px 8px'
  };

  const sendButtonStyle = {
    ...buttonStyle,
    background: input.trim() && !disabled && !isLoading ? '#1f2937' : '#e5e7eb',
    color: input.trim() && !disabled && !isLoading ? 'white' : '#9ca3af'
  };

  return (
    <div style={promptBarStyle}>
      <div style={containerStyle}>
        {/* Plus button */}
        <button 
          style={buttonStyle}
          onClick={handlePlusClick}
          disabled={disabled}
          title="Attach files"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <line x1="12" y1="5" x2="12" y2="19"></line>
            <line x1="5" y1="12" x2="19" y2="12"></line>
          </svg>
        </button>

        {/* Fire button */}
        <button 
          style={{...buttonStyle, fontSize: '18px'}}
          onClick={handleFirelaneClick}
          disabled={disabled}
          title="Firelanes & Firebots"
        >
          🔥
        </button>

        {/* Textarea */}
        <div style={{ flex: 1, minWidth: 0 }}>
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={disabled || isLoading}
            rows={1}
            style={textareaStyle}
          />
        </div>

        {/* Mic button */}
        <button 
          style={{
            ...buttonStyle,
            background: isRecording ? '#ef4444' : 'transparent',
            color: isRecording ? 'white' : '#6b7280'
          }}
          onClick={handleVoiceClick}
          disabled={disabled}
          title={isRecording ? "Stop recording" : "Voice input"}
        >
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
            <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
            <line x1="12" y1="19" x2="12" y2="23"></line>
            <line x1="8" y1="23" x2="16" y2="23"></line>
          </svg>
        </button>

        {/* Send button */}
        <button 
          style={sendButtonStyle}
          onClick={handleSubmit}
          disabled={!input.trim() || disabled || isLoading}
          title="Send message (Enter)"
        >
          {isLoading ? (
            <div style={{ animation: 'spin 1s linear infinite' }}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="12" cy="12" r="10"/>
                <path d="M12 6v6l4 2"/>
              </svg>
            </div>
          ) : (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="12" y1="19" x2="12" y2="5"></line>
              <polyline points="5,12 12,5 19,12"></polyline>
            </svg>
          )}
        </button>
      </div>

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
