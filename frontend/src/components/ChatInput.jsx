import React, { useState, useRef, useEffect } from 'react';
import { useApp } from '../App.jsx';

export default function ChatInput({ 
  onSend, 
  onLaunchLane, 
  disabled = false, 
  currentMode = 'chat',
  voiceRecording = false,
  onVoiceToggle,
  featuresAvailable = {}
}) {
  const [input, setInput] = useState('');
  const [isExpanded, setIsExpanded] = useState(false);
  const [showModeHelp, setShowModeHelp] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const inputRef = useRef(null);
  const fileInputRef = useRef(null);

  // Auto-resize textarea
  useEffect(() => {
    if (inputRef.current) {
      inputRef.current.style.height = 'auto';
      inputRef.current.style.height = inputRef.current.scrollHeight + 'px';
    }
  }, [input]);

  // Focus input when mode changes
  useEffect(() => {
    if (inputRef.current && !voiceRecording) {
      inputRef.current.focus();
    }
  }, [currentMode, voiceRecording]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (input.trim() && !disabled) {
      onSend(input.trim());
      setInput('');
      setIsExpanded(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleFileUpload = async (files) => {
    if (!featuresAvailable.multiModalAI) return;
    
    for (const file of files) {
      if (file.type.startsWith('image/')) {
        // Handle image upload for multimodal AI
        const formData = new FormData();
        formData.append('image', file);
        
        try {
          const response = await fetch('/api/multimodal/image/analyze', {
            method: 'POST',
            body: formData
          });
          
          if (response.ok) {
            const result = await response.json();
            onSend(`Analyze this image: ${file.name}\n\nAnalysis: ${result.analysis}`);
          }
        } catch (error) {
          console.error('Image upload failed:', error);
        }
      }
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
    handleFileUpload(files);
  };

  const getModePromptText = () => {
    switch (currentMode) {
      case 'voice':
        return voiceRecording ? 'Listening... Click to stop recording' : 'Click microphone to start voice conversation';
      case 'code':
        return 'Ask about code, request code generation, or paste code to execute';
      case 'multimodal':
        return 'Describe images to generate, upload images to analyze, or request visual content';
      default:
        return 'Type your message or ask me anything...';
    }
  };

  const getModeExamples = () => {
    switch (currentMode) {
      case 'voice':
        return [
          'Start voice conversation',
          'Read my message aloud',
          'Voice chat about my project'
        ];
      case 'code':
        return [
          'Write a Python function to...',
          'Debug this code: ```python\\ncode here\\n```',
          'Execute: print("Hello World")'
        ];
      case 'multimodal':
        return [
          'Generate an image of a sunset',
          'Create a logo for my company',
          'Analyze the uploaded screenshot'
        ];
      default:
        return [
          'Help me write an email',
          'Explain quantum computing',
          'Plan my day'
        ];
    }
  };

  return (
    <div className="relative">
      {/* Drag overlay for file uploads */}
      {dragOver && featuresAvailable.multiModalAI && (
        <div className="absolute inset-0 bg-primary-500 bg-opacity-20 border-2 border-dashed border-primary-500 flex items-center justify-center z-50 rounded-lg">
          <div className="text-center">
            <div className="text-4xl mb-2">📁</div>
            <p className="text-primary-700 font-medium">Drop images here to analyze</p>
          </div>
        </div>
      )}

      <div 
        className={`bg-white border-t border-gray-200 p-4 ${dragOver ? 'border-primary-500' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        {/* Mode indicator and help */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <div className={`status-indicator ${
              currentMode === 'chat' ? 'status-info' :
              currentMode === 'voice' ? 'status-success' :
              currentMode === 'code' ? 'status-warning' :
              'bg-purple-50 text-purple-700'
            }`}>
              <span className="text-sm">
                {currentMode === 'chat' && '💬 Chat Mode'}
                {currentMode === 'voice' && '🎤 Voice Mode'}
                {currentMode === 'code' && '💻 Code Mode'}
                {currentMode === 'multimodal' && '🎨 Visual Mode'}
              </span>
            </div>
            
            <button
              onClick={() => setShowModeHelp(!showModeHelp)}
              className="btn btn-ghost btn-sm text-gray-400 hover:text-gray-600"
            >
              ❓
            </button>
          </div>

          <div className="flex items-center gap-2">
            {/* Advanced feature buttons */}
            {featuresAvailable.firelaneBuilder && (
              <button
                onClick={onLaunchLane}
                className="btn btn-outline btn-sm"
                title="Launch Workflow Builder"
              >
                🔥 Workflows
              </button>
            )}
            
            {featuresAvailable.multiModalAI && currentMode !== 'multimodal' && (
              <button
                onClick={() => fileInputRef.current?.click()}
                className="btn btn-outline btn-sm"
                title="Upload Image"
              >
                📁 Upload
              </button>
            )}
          </div>
        </div>

        {/* Help panel */}
        {showModeHelp && (
          <div className="mb-4 p-4 bg-gray-50 rounded-lg border border-gray-200">
            <h4 className="font-medium text-gray-900 mb-2">
              {currentMode.charAt(0).toUpperCase() + currentMode.slice(1)} Mode Help
            </h4>
            <p className="text-sm text-gray-600 mb-3">
              {getModePromptText()}
            </p>
            <div className="text-sm text-gray-500">
              <strong>Examples:</strong>
              <ul className="mt-1 space-y-1">
                {getModeExamples().map((example, index) => (
                  <li key={index} className="flex items-start gap-2">
                    <span className="text-gray-400">•</span>
                    <button
                      onClick={() => setInput(example)}
                      className="text-left hover:text-primary-600 transition-colors"
                    >
                      {example}
                    </button>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* Voice recording indicator */}
        {voiceRecording && (
          <div className="mb-4 p-4 bg-error-50 border border-error-200 rounded-lg">
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <div className="w-3 h-3 bg-error-500 rounded-full animate-pulse"></div>
                <span className="text-error-700 font-medium">Recording...</span>
              </div>
              <button
                onClick={onVoiceToggle}
                className="btn btn-sm bg-error-500 text-white hover:bg-error-600"
              >
                Stop Recording
              </button>
            </div>
          </div>
        )}

        {/* Main input form */}
        <form onSubmit={handleSubmit} className="space-y-3">
          <div className="flex items-end gap-3">
            {/* Text input */}
            <div className="flex-1 relative">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyPress={handleKeyPress}
                onFocus={() => setIsExpanded(true)}
                onBlur={() => {
                  setTimeout(() => setIsExpanded(false), 100);
                }}
                placeholder={voiceRecording ? 'Voice recording active...' : getModePromptText()}
                disabled={disabled || voiceRecording}
                className={`input resize-none transition-all duration-200 ${
                  isExpanded || input ? 'min-h-[100px]' : 'min-h-[44px]'
                } ${disabled || voiceRecording ? 'opacity-50' : ''}`}
                rows={1}
              />
              
              {/* Character count for longer messages */}
              {input.length > 100 && (
                <div className="absolute bottom-2 right-2 text-xs text-gray-400">
                  {input.length}
                </div>
              )}
            </div>

            {/* Action buttons */}
            <div className="flex items-center gap-2">
              {/* Voice button */}
              {featuresAvailable.voiceConversations && (
                <button
                  type="button"
                  onClick={onVoiceToggle}
                  className={`btn ${voiceRecording ? 'bg-error-500 text-white' : 'btn-outline'} flex-shrink-0`}
                  title={voiceRecording ? 'Stop recording' : 'Start voice input'}
                >
                  🎤
                </button>
              )}

              {/* Send button */}
              <button
                type="submit"
                disabled={disabled || !input.trim() || voiceRecording}
                className="btn btn-primary flex-shrink-0 disabled:opacity-50 disabled:cursor-not-allowed"
                title="Send message (Enter)"
              >
                {disabled ? (
                  <div className="loading-spinner w-4 h-4 border-white border-opacity-30 border-t-white"></div>
                ) : (
                  '📤'
                )}
              </button>
            </div>
          </div>

          {/* Quick actions for current mode */}
          {isExpanded && !voiceRecording && (
            <div className="flex flex-wrap gap-2 pt-2 border-t border-gray-200">
              {currentMode === 'code' && (
                <>
                  <button
                    type="button"
                    onClick={() => setInput('```python\n# Write your code here\n\n```')}
                    className="btn btn-ghost btn-sm text-gray-600"
                  >
                    🐍 Python
                  </button>
                  <button
                    type="button"
                    onClick={() => setInput('```javascript\n// Write your code here\n\n```')}
                    className="btn btn-ghost btn-sm text-gray-600"
                  >
                    🟨 JavaScript
                  </button>
                </>
              )}
              
              {currentMode === 'multimodal' && (
                <>
                  <button
                    type="button"
                    onClick={() => setInput('Generate an image of ')}
                    className="btn btn-ghost btn-sm text-gray-600"
                  >
                    🎨 Generate Image
                  </button>
                  <button
                    type="button"
                    onClick={() => setInput('Create a video showing ')}
                    className="btn btn-ghost btn-sm text-gray-600"
                  >
                    🎬 Create Video
                  </button>
                </>
              )}
              
              {currentMode === 'voice' && (
                <button
                  type="button"
                  onClick={() => setInput('Read this aloud: ')}
                  className="btn btn-ghost btn-sm text-gray-600"
                >
                  🔊 Text to Speech
                </button>
              )}
              
              {/* Universal quick actions */}
              <button
                type="button"
                onClick={() => setInput('')}
                className="btn btn-ghost btn-sm text-gray-600"
              >
                🗑️ Clear
              </button>
            </div>
          )}
        </form>

        {/* Hidden file input */}
        <input
          ref={fileInputRef}
          type="file"
          accept="image/*"
          multiple
          onChange={(e) => handleFileUpload(Array.from(e.target.files))}
          className="hidden"
        />
      </div>
    </div>
  );
}