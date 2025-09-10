/**
 * CAT CHAT Emoji Utilities
 * Commercial-safe emoji support using MIT-licensed emoji-js
 * 
 * This module provides safe emoji rendering and fallbacks for CAT CHAT
 * All emojis used are open source and commercially safe
 */

import React from 'react';

// Commercial-safe emoji mappings (MIT licensed)
export const CATCHAT_EMOJIS = {
  // Cat-themed emojis
  cat: '🐱',
  catHeart: '😻',
  catWink: '😽',
  catKiss: '😘',
  paw: '🐾',
  
  // Feedback emojis
  thumbsUp: '👍',
  thumbsDown: '👎',
  heart: '❤️',
  check: '✅',
  cross: '❌',
  warning: '⚠️',
  star: '⭐',
  fire: '🔥',
  
  // Communication emojis
  speech: '💬',
  thought: '💭',
  exclamation: '❗',
  question: '❓',
  bulb: '💡',
  rocket: '🚀',
  
  // Status emojis
  loading: '⏳',
  success: '✨',
  error: '💥',
  info: 'ℹ️',
  
  // Fun emojis
  party: '🎉',
  magic: '✨',
  sparkles: '💫',
  rainbow: '🌈'
};

// Text-based fallbacks for emoji support
export const EMOJI_FALLBACKS = {
  cat: ':cat:',
  catHeart: ':heart_eyes_cat:',
  catWink: ':winking_cat:',
  catKiss: ':kissing_cat:',
  paw: ':paw_prints:',
  thumbsUp: ':+1:',
  thumbsDown: ':-1:',
  heart: '<3',
  check: '[✓]',
  cross: '[✗]',
  warning: '[!]',
  star: '[*]',
  fire: '[fire]',
  speech: '[chat]',
  thought: '[...]',
  exclamation: '[!]',
  question: '[?]',
  bulb: '[idea]',
  rocket: '[rocket]',
  loading: '[...]',
  success: '[ok]',
  error: '[err]',
  info: '[i]',
  party: '[party]',
  magic: '[magic]',
  sparkles: '[sparkle]',
  rainbow: '[rainbow]'
};

/**
 * Get emoji with fallback support
 * @param {string} name - Emoji name from CATCHAT_EMOJIS
 * @param {boolean} useFallback - Whether to use text fallback if emoji not supported
 * @returns {string} Emoji or fallback text
 */
export function getEmoji(name, useFallback = false) {
  if (useFallback && !supportsEmoji()) {
    return EMOJI_FALLBACKS[name] || name;
  }
  return CATCHAT_EMOJIS[name] || '';
}

/**
 * Check if browser supports emoji rendering
 * @returns {boolean} True if emoji supported
 */
export function supportsEmoji() {
  if (typeof window === 'undefined') return false;
  
  // Create a canvas to test emoji rendering
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  
  if (!ctx) return false;
  
  canvas.width = 20;
  canvas.height = 20;
  
  // Draw a test emoji
  ctx.fillStyle = '#000';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = '16px Arial';
  ctx.fillText('😀', 10, 10);
  
  // Check if anything was drawn (basic emoji support test)
  const imageData = ctx.getImageData(0, 0, 20, 20);
  const hasPixels = imageData.data.some(pixel => pixel !== 0);
  
  return hasPixels;
}

/**
 * Convert text with :emoji: syntax to actual emojis
 * @param {string} text - Text with :emoji: patterns
 * @returns {string} Text with emojis replaced
 */
export function parseEmojiText(text) {
  if (!text || typeof text !== 'string') return text;
  
  // Replace :emoji_name: patterns with actual emojis
  return text.replace(/:([a-zA-Z_]+):/g, (match, emojiName) => {
    const emoji = CATCHAT_EMOJIS[emojiName];
    return emoji || match; // Return original if not found
  });
}

/**
 * Render emoji component with accessibility
 * @param {string} name - Emoji name
 * @param {object} props - Additional props
 * @returns {JSX.Element} Emoji span element
 */
export function EmojiSpan({ name, alt, className = '', title, ...props }) {
  const emoji = getEmoji(name);
  const fallback = EMOJI_FALLBACKS[name];
  
  if (!emoji) {
    return <span className={`emoji-fallback ${className}`} title={title || fallback} {...props}>{fallback}</span>;
  }
  
  return (
    <span
      className={`emoji ${className}`}
      role="img"
      aria-label={alt || title || fallback}
      title={title || alt || fallback}
      {...props}
    >
      {emoji}
    </span>
  );
}

/**
 * Create emoji button component
 * @param {object} props - Button props including emoji name
 * @returns {JSX.Element} Clickable emoji button
 */
export function EmojiButton({ emojiName, onClick, className = '', disabled = false, ...props }) {
  const emoji = getEmoji(emojiName);
  const fallback = EMOJI_FALLBACKS[emojiName];
  
  return (
    <button
      className={`emoji-btn ${className} ${disabled ? 'disabled' : ''}`}
      onClick={disabled ? undefined : onClick}
      disabled={disabled}
      title={fallback}
      aria-label={`${fallback} button`}
      {...props}
    >
      {emoji || fallback}
    </button>
  );
}

/**
 * Sanitize user input emojis to prevent issues
 * @param {string} text - User input text
 * @returns {string} Sanitized text
 */
export function sanitizeEmojiInput(text) {
  if (!text || typeof text !== 'string') return text;
  
  // Remove potentially problematic emoji sequences
  // This is a basic filter - expand as needed
  return text
    .replace(/[\u{1F1E6}-\u{1F1FF}]{2}/gu, '') // Remove flag emojis
    .replace(/[\u{FE00}-\u{FE0F}]/gu, '') // Remove variation selectors
    .trim();
}

// Export constants for direct use
export { CATCHAT_EMOJIS as emojis, EMOJI_FALLBACKS as fallbacks };
