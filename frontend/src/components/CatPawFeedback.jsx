import React, { useState } from 'react';
import { EmojiSpan, getEmoji } from '../utils/emojiUtils';

const CatPawFeedback = ({ messageId, messageContent, userQuery, onFeedback }) => {
  const [feedback, setFeedback] = useState(null);
  const [copied, setCopied] = useState(false);

  const handleFeedback = (type) => {
    setFeedback(type);
    
    // Send feedback to backend with full context for learning
    fetch('/api/chat/feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        messageId,
        feedback: type,
        timestamp: new Date().toISOString(),
        messageContent: messageContent || document.querySelector(`[data-message-id="${messageId}"]`)?.textContent,
        userQuery: userQuery || ''
      })
    }).then(res => res.json())
      .then(data => {
        if (data.insights_extracted) {
          console.log('✨ Learning from your feedback!');
        }
      });
    
    // Call parent callback if provided
    if (onFeedback) {
      onFeedback(messageId, type);
    }
  };

  const handleCopy = (text) => {
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="cat-paw-feedback flex items-center space-x-3 mt-2">
      {/* Green Cat Paw - Yes/Agree */}
      <button
        onClick={() => handleFeedback('yes')}
        className={`cat-paw-btn transition-all ${
          feedback === 'yes' 
            ? 'scale-110 opacity-100' 
            : feedback === 'no' 
            ? 'opacity-30' 
            : 'hover:scale-105 opacity-70 hover:opacity-100'
        }`}
        title="Yes, this is correct!"
      >
        <svg 
          width="32" 
          height="32" 
          viewBox="0 0 100 100" 
          className={feedback === 'yes' ? 'fill-green-500' : 'fill-gray-400 hover:fill-green-400'}
        >
          {/* Cat paw shape */}
          <ellipse cx="50" cy="60" rx="25" ry="30" />
          {/* Toe beans */}
          <ellipse cx="40" cy="45" rx="8" ry="10" />
          <ellipse cx="60" cy="45" rx="8" ry="10" />
          <ellipse cx="35" cy="35" rx="6" ry="8" />
          <ellipse cx="50" cy="33" rx="6" ry="8" />
          <ellipse cx="65" cy="35" rx="6" ry="8" />
        </svg>
      </button>

      {/* Red Cat Paw - No/Disagree */}
      <button
        onClick={() => handleFeedback('no')}
        className={`cat-paw-btn transition-all ${
          feedback === 'no' 
            ? 'scale-110 opacity-100' 
            : feedback === 'yes' 
            ? 'opacity-30' 
            : 'hover:scale-105 opacity-70 hover:opacity-100'
        }`}
        title="No, this needs correction"
      >
        <svg 
          width="32" 
          height="32" 
          viewBox="0 0 100 100" 
          className={feedback === 'no' ? 'fill-red-500' : 'fill-gray-400 hover:fill-red-400'}
        >
          {/* Cat paw shape */}
          <ellipse cx="50" cy="60" rx="25" ry="30" />
          {/* Toe beans */}
          <ellipse cx="40" cy="45" rx="8" ry="10" />
          <ellipse cx="60" cy="45" rx="8" ry="10" />
          <ellipse cx="35" cy="35" rx="6" ry="8" />
          <ellipse cx="50" cy="33" rx="6" ry="8" />
          <ellipse cx="65" cy="35" rx="6" ry="8" />
        </svg>
      </button>

      {/* Copy button */}
      <button
        onClick={() => handleCopy(document.querySelector(`[data-message-id="${messageId}"]`)?.textContent)}
        className="copy-btn opacity-70 hover:opacity-100 transition-opacity"
        title={copied ? "Copied!" : "Copy message"}
      >
        {copied ? (
          <svg width="24" height="24" viewBox="0 0 24 24" className="fill-green-500">
            <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41L9 16.17z"/>
          </svg>
        ) : (
          <svg width="24" height="24" viewBox="0 0 24 24" className="fill-gray-400 hover:fill-gray-200">
            <path d="M16 1H4c-1.1 0-2 .9-2 2v14h2V3h12V1zm3 4H8c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h11c1.1 0 2-.9 2-2V7c0-1.1-.9-2-2-2zm0 16H8V7h11v14z"/>
          </svg>
        )}
      </button>

      {/* Feedback text */}
      {feedback && (
        <span className={`text-sm ml-2 ${
          feedback === 'yes' ? 'text-green-400' : 'text-red-400'
        }`}>
          <EmojiSpan name={feedback === 'yes' ? 'check' : 'cross'} /> 
          {feedback === 'yes' ? ' Marked as correct' : ' Marked for review'}
        </span>
      )}
    </div>
  );
};

export default CatPawFeedback;
