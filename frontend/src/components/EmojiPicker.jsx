import React, { useState, useRef, useEffect } from 'react';
import { CATCHAT_EMOJIS, EmojiButton } from '../utils/emojiUtils.jsx';

const EmojiPicker = ({ onEmojiSelect, isOpen, onClose, position = { top: 0, left: 0 } }) => {
  const pickerRef = useRef(null);

  // Close picker when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (pickerRef.current && !pickerRef.current.contains(event.target)) {
        onClose();
      }
    };

    if (isOpen) {
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  // Organize emojis by category
  const emojiCategories = {
    'Cat & Paw': ['cat', 'catHeart', 'catWink', 'catKiss', 'paw'],
    'Feedback': ['thumbsUp', 'thumbsDown', 'heart', 'check', 'cross', 'warning', 'star'],
    'Communication': ['speech', 'thought', 'exclamation', 'question', 'bulb', 'rocket'],
    'Status': ['loading', 'success', 'error', 'info', 'fire'],
    'Fun': ['party', 'magic', 'sparkles', 'rainbow']
  };

  const handleEmojiClick = (emojiName) => {
    onEmojiSelect(emojiName, CATCHAT_EMOJIS[emojiName]);
    onClose();
  };

  return (
    <div 
      ref={pickerRef}
      className="emoji-picker"
      style={{
        top: position.top,
        left: position.left,
        transform: 'translateY(8px)'
      }}
    >
      {Object.entries(emojiCategories).map(([categoryName, emojis]) => (
        <div key={categoryName} className="emoji-category">
          <h4>{categoryName}</h4>
          {emojis.map((emojiName) => (
            <EmojiButton
              key={emojiName}
              emojiName={emojiName}
              onClick={() => handleEmojiClick(emojiName)}
              className="emoji-picker-btn"
              title={`Insert ${emojiName} emoji`}
            />
          ))}
        </div>
      ))}
      
      <div className="emoji-picker-footer">
        <small style={{ color: 'var(--color-gray-500)', fontSize: '0.75em' }}>
          Commercial-safe emojis • Click to insert
        </small>
      </div>
    </div>
  );
};

export default EmojiPicker;
