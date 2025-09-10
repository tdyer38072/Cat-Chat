// [CLAUDE ENHANCEMENT] - Enhanced chat input with better UX and accessibility
import React, { useState, useRef, useEffect } from 'react';
import MicButton from './MicButton.jsx';
import { UI_CONFIG } from '../config.js';

export default function ChatInput({ onSend, onLaunchLane, disabled = false }) {
  const [input, setInput] = useState('');
  const [isRecording, setIsRecording] = useState(false);
  const textareaRef = useRef(null);
  
  // [CLAUDE ENHANCEMENT] - Auto-resize textarea based on content
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  }, [input]);

  // [CLAUDE ENHANCEMENT] - Focus textarea on mount
  useEffect(() => {
    textareaRef.current?.focus();
  }, []);

  const handleSend = () => {
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
      // Reset textarea height
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e) => {
    // [CLAUDE ENHANCEMENT] - Send on Enter, new line on Shift+Enter
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // [CLAUDE ENHANCEMENT] - Character counter
  const charCount = input.length;
  const maxChars = UI_CONFIG.MAX_MESSAGE_LENGTH;
  const isNearLimit = charCount > maxChars * 0.9;
  const isOverLimit = charCount > maxChars;

  return (
    <div style={{
      display: 'flex',
      justifyContent: 'center',
      padding: '1rem 1.5rem 1.5rem',
      background: 'white',
      borderTop: '1px solid #e5e7eb'
    }}>
      <div style={{
        position: 'relative',
        width: '100%',
        maxWidth: '48rem'
      }}>
        {/* [CLAUDE ENHANCEMENT] - Input container with focus styles */}
        <div style={{
          position: 'relative',
          display: 'flex',
          alignItems: 'flex-end',
          background: '#f9fafb',
          borderRadius: '0.75rem',
          border: '1px solid #e5e7eb',
          padding: '0.5rem',
          transition: 'all 0.2s',
          ...(disabled && {
            opacity: 0.5,
            cursor: 'not-allowed'
          })
        }}>
          {/* [CLAUDE ENHANCEMENT] - Launch Lane button */}
          <button
            onClick={onLaunchLane}
            disabled={disabled}
            title="Launch FireLane"
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              width: '2rem',
              height: '2rem',
              background: 'transparent',
              border: 'none',
              borderRadius: '0.5rem',
              fontSize: '1.25rem',
              cursor: disabled ? 'not-allowed' : 'pointer',
              transition: 'all 0.2s',
              opacity: disabled ? 0.5 : 1
            }}
            onMouseEnter={(e) => !disabled && (e.target.style.background = '#e5e7eb')}
            onMouseLeave={(e) => (e.target.style.background = 'transparent')}
          >
            🚀
          </button>

          {/* [CLAUDE ENHANCEMENT] - Textarea with proper sizing */}
          <textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => {
              if (e.target.value.length <= maxChars) {
                setInput(e.target.value);
              }
            }}
            onKeyDown={handleKeyDown}
            disabled={disabled}
            placeholder={disabled ? "Connecting..." : "Type a message..."}
            style={{
              flex: 1,
              padding: '0.5rem',
              background: 'transparent',
              border: 'none',
              outline: 'none',
              fontSize: '0.875rem',
              lineHeight: '1.5',
              resize: 'none',
              minHeight: '2rem',
              maxHeight: '7.5rem',
              fontFamily: 'inherit',
              color: isOverLimit ? '#ef4444' : '#111827'
            }}
            rows={1}
          />

          {/* [CLAUDE ENHANCEMENT] - Action buttons container */}
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '0.25rem'
          }}>
            {/* Character count */}
            {input.length > 0 && (
              <span style={{
                fontSize: '0.75rem',
                color: isOverLimit ? '#ef4444' : isNearLimit ? '#f59e0b' : '#9ca3af',
                marginRight: '0.25rem'
              }}>
                {charCount}/{maxChars}
              </span>
            )}

            {/* [CLAUDE ENHANCEMENT] - Mic button */}
            <MicButton
              isRecording={isRecording}
              onToggle={() => setIsRecording(!isRecording)}
              disabled={disabled}
            />

            {/* [CLAUDE ENHANCEMENT] - Send button */}
            <button
              onClick={handleSend}
              disabled={disabled || !input.trim() || isOverLimit}
              title="Send message (Enter)"
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                width: '2rem',
                height: '2rem',
                background: input.trim() && !isOverLimit ? '#2563eb' : 'transparent',
                color: input.trim() && !isOverLimit ? 'white' : '#9ca3af',
                border: 'none',
                borderRadius: '0.5rem',
                fontSize: '1rem',
                cursor: disabled || !input.trim() || isOverLimit ? 'not-allowed' : 'pointer',
                transition: 'all 0.2s',
                opacity: disabled ? 0.5 : 1
              }}
              onMouseEnter={(e) => {
                if (!disabled && input.trim() && !isOverLimit) {
                  e.target.style.background = '#1d4ed8';
                }
              }}
              onMouseLeave={(e) => {
                if (input.trim() && !isOverLimit) {
                  e.target.style.background = '#2563eb';
                }
              }}
            >
              <svg
                width="16"
                height="16"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <line x1="22" y1="2" x2="11" y2="13"></line>
                <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
              </svg>
            </button>
          </div>
        </div>

        {/* [CLAUDE ENHANCEMENT] - Helper text */}
        {disabled && (
          <div style={{
            position: 'absolute',
            bottom: '-1.25rem',
            left: '0.5rem',
            fontSize: '0.75rem',
            color: '#ef4444'
          }}>
            Backend connection required
          </div>
        )}
      </div>
    </div>
  );
}