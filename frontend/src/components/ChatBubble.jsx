import React, { useState } from 'react';

export default function ChatBubble({ 
  message, 
  isUser = false, 
  activeAgent = 'claude',
  currentMode = 'chat',
  showMode = false
}) {
  const [showMetadata, setShowMetadata] = useState(false);
  const [imageError, setImageError] = useState(false);

  // Format timestamp
  const formatTime = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString([], { 
      hour: '2-digit', 
      minute: '2-digit' 
    });
  };

  // Get agent avatar and name
  const getAgentInfo = () => {
    switch (activeAgent) {
      case 'openai':
        return { avatar: '🤖', name: 'OpenAI' };
      case 'claude':
        return { avatar: '🧠', name: 'Claude' };
      default:
        return { avatar: '🐱', name: 'CAT CHAT' };
    }
  };

  // Parse message content for special formats
  const parseMessageContent = (content) => {
    // Handle code blocks
    const codeBlockRegex = /```(\w+)?\n([\s\S]*?)```/g;
    const parts = [];
    let lastIndex = 0;
    let match;

    while ((match = codeBlockRegex.exec(content)) !== null) {
      // Add text before code block
      if (match.index > lastIndex) {
        parts.push({
          type: 'text',
          content: content.slice(lastIndex, match.index)
        });
      }

      // Add code block
      parts.push({
        type: 'code',
        language: match[1] || 'text',
        content: match[2].trim()
      });

      lastIndex = match.index + match[0].length;
    }

    // Add remaining text
    if (lastIndex < content.length) {
      parts.push({
        type: 'text',
        content: content.slice(lastIndex)
      });
    }

    return parts.length > 0 ? parts : [{ type: 'text', content }];
  };

  // Render code block
  const renderCodeBlock = (code, language) => (
    <div className="mt-3 mb-3 bg-gray-900 rounded-lg overflow-hidden">
      <div className="flex items-center justify-between px-4 py-2 bg-gray-800 border-b border-gray-700">
        <span className="text-xs text-gray-300 font-mono">{language}</span>
        <button
          onClick={() => navigator.clipboard.writeText(code)}
          className="text-xs text-gray-400 hover:text-white transition-colors"
        >
          📋 Copy
        </button>
      </div>
      <pre className="p-4 text-sm text-gray-100 font-mono overflow-x-auto">
        <code>{code}</code>
      </pre>
    </div>
  );

  // Render message content with formatting
  const renderContent = () => {
    const parts = parseMessageContent(message.content);
    
    return (
      <div className="space-y-2">
        {parts.map((part, index) => (
          <div key={index}>
            {part.type === 'code' ? (
              renderCodeBlock(part.content, part.language)
            ) : (
              <div className="whitespace-pre-wrap">
                {part.content.split('\n').map((line, lineIndex) => (
                  <div key={lineIndex}>
                    {line || <br />}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    );
  };

  // Handle special message types based on metadata
  const renderSpecialContent = () => {
    const metadata = message.metadata || {};
    
    // Image generation result
    if (metadata.image_path) {
      return (
        <div className="mt-3">
          <div className="border border-gray-200 rounded-lg overflow-hidden">
            {!imageError ? (
              <img
                src={`/api/multimodal/generated/${metadata.image_path}`}
                alt="Generated image"
                className="w-full max-w-md"
                onError={() => setImageError(true)}
              />
            ) : (
              <div className="p-4 bg-gray-100 text-center">
                <div className="text-gray-500">🖼️ Image could not be loaded</div>
              </div>
            )}
          </div>
        </div>
      );
    }
    
    // Video generation result
    if (metadata.video_path) {
      return (
        <div className="mt-3">
          <div className="border border-gray-200 rounded-lg overflow-hidden">
            <video
              controls
              className="w-full max-w-md"
              src={`/api/multimodal/generated/${metadata.video_path}`}
            >
              Your browser does not support video playback.
            </video>
          </div>
        </div>
      );
    }
    
    // Audio/voice result
    if (metadata.audio_path) {
      return (
        <div className="mt-3">
          <div className="flex items-center gap-3 p-3 bg-gray-100 rounded-lg">
            <span className="text-2xl">🔊</span>
            <audio
              controls
              className="flex-1"
              src={`/api/voice/audio/${metadata.audio_path}`}
            >
              Your browser does not support audio playback.
            </audio>
          </div>
        </div>
      );
    }
    
    // Code execution result
    if (metadata.execution_result) {
      return (
        <div className="mt-3">
          <div className="bg-gray-900 rounded-lg overflow-hidden">
            <div className="px-4 py-2 bg-gray-800 border-b border-gray-700">
              <span className="text-xs text-gray-300">Execution Result</span>
            </div>
            <pre className="p-4 text-sm text-green-400 font-mono">
              {metadata.execution_result.output || metadata.execution_result.error}
            </pre>
          </div>
        </div>
      );
    }
    
    return null;
  };

  // Get mode badge color
  const getModeColor = (mode) => {
    switch (mode) {
      case 'voice': return 'bg-green-100 text-green-700';
      case 'code': return 'bg-yellow-100 text-yellow-700';
      case 'multimodal': return 'bg-purple-100 text-purple-700';
      default: return 'bg-blue-100 text-blue-700';
    }
  };

  const agentInfo = getAgentInfo();

  return (
    <div className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'}`}>
      {/* Avatar for assistant messages */}
      {!isUser && (
        <div className="flex-shrink-0">
          <div className="w-8 h-8 bg-primary-100 rounded-full flex items-center justify-center text-sm">
            {agentInfo.avatar}
          </div>
        </div>
      )}

      {/* Message content */}
      <div className={`max-w-3xl ${isUser ? 'order-first' : ''}`}>
        {/* Message header */}
        <div className={`flex items-center gap-2 mb-1 ${isUser ? 'justify-end' : 'justify-start'}`}>
          <span className="text-xs text-gray-500">
            {isUser ? 'You' : agentInfo.name}
          </span>
          
          {/* Mode indicator */}
          {showMode && message.mode && (
            <span className={`text-xs px-2 py-1 rounded-full ${getModeColor(message.mode)}`}>
              {message.mode}
            </span>
          )}
          
          <span className="text-xs text-gray-400">
            {formatTime(message.timestamp)}
          </span>
          
          {/* Metadata toggle */}
          {message.metadata && Object.keys(message.metadata).length > 0 && (
            <button
              onClick={() => setShowMetadata(!showMetadata)}
              className="text-xs text-gray-400 hover:text-gray-600"
            >
              ℹ️
            </button>
          )}
        </div>

        {/* Message bubble */}
        <div
          className={`relative p-4 rounded-lg shadow-sm ${
            isUser
              ? 'bg-primary-600 text-white ml-8'
              : message.error
              ? 'bg-error-50 border border-error-200 text-error-800 mr-8'
              : 'bg-white border border-gray-200 text-gray-900 mr-8'
          }`}
        >
          {/* Main content */}
          <div className="text-sm">
            {renderContent()}
          </div>

          {/* Special content (images, videos, etc.) */}
          {renderSpecialContent()}

          {/* Message actions */}
          <div className={`flex items-center gap-2 mt-3 pt-2 border-t ${
            isUser ? 'border-primary-500' : 'border-gray-200'
          }`}>
            <button
              onClick={() => navigator.clipboard.writeText(message.content)}
              className={`text-xs ${
                isUser ? 'text-primary-100 hover:text-white' : 'text-gray-400 hover:text-gray-600'
              } transition-colors`}
            >
              📋 Copy
            </button>
            
            {!isUser && !message.error && (
              <button
                className="text-xs text-gray-400 hover:text-gray-600 transition-colors"
                title="Regenerate response"
              >
                🔄 Regenerate
              </button>
            )}
            
            {/* Voice playback for text messages */}
            {!isUser && !message.metadata?.audio_path && (
              <button
                className="text-xs text-gray-400 hover:text-gray-600 transition-colors"
                title="Read aloud"
              >
                🔊 Read
              </button>
            )}
          </div>

          {/* Metadata panel */}
          {showMetadata && message.metadata && (
            <div className="mt-3 pt-3 border-t border-gray-200">
              <div className="text-xs text-gray-500">
                <strong>Metadata:</strong>
                <pre className="mt-1 text-xs bg-gray-50 p-2 rounded overflow-x-auto">
                  {JSON.stringify(message.metadata, null, 2)}
                </pre>
              </div>
            </div>
          )}

          {/* Message tail */}
          <div
            className={`absolute top-4 w-3 h-3 transform rotate-45 ${
              isUser
                ? 'bg-primary-600 -right-1'
                : message.error
                ? 'bg-error-50 -left-1'
                : 'bg-white border-l border-t border-gray-200 -left-1'
            }`}
          />
        </div>
      </div>

      {/* Avatar for user messages */}
      {isUser && (
        <div className="flex-shrink-0">
          <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center text-white text-sm font-medium">
            U
          </div>
        </div>
      )}
    </div>
  );
}