// [CLAUDE ENHANCEMENT] - Complete mic button with recording functionality
import React, { useEffect, useState, useRef } from 'react';
import { FEATURES } from '../config.js';

export default function MicButton({ isRecording, onToggle, disabled = false }) {
  const [hasPermission, setHasPermission] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);

  // [CLAUDE ENHANCEMENT] - Check for microphone permission on mount
  useEffect(() => {
    if (FEATURES.ENABLE_VOICE && navigator.mediaDevices) {
      checkMicPermission();
    }
  }, []);

  const checkMicPermission = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      stream.getTracks().forEach(track => track.stop());
      setHasPermission(true);
    } catch (error) {
      console.error('Microphone permission denied:', error);
      setHasPermission(false);
    }
  };

  // [CLAUDE ENHANCEMENT] - Handle recording start/stop
  const handleToggle = async () => {
    if (!FEATURES.ENABLE_VOICE || disabled || !hasPermission) {
      if (!hasPermission) {
        alert('Microphone permission is required for voice input');
        await checkMicPermission();
      }
      return;
    }

    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
    onToggle();
  };

  const startRecording = async () => {
    try {
      setIsLoading(true);
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      
      mediaRecorderRef.current = new MediaRecorder(stream, {
        mimeType: 'audio/webm'
      });
      
      chunksRef.current = [];
      
      mediaRecorderRef.current.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };
      
      mediaRecorderRef.current.onstop = async () => {
        const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
        await processAudioBlob(blob);
        stream.getTracks().forEach(track => track.stop());
      };
      
      mediaRecorderRef.current.start(100); // Collect data every 100ms
      setIsLoading(false);
    } catch (error) {
      console.error('Failed to start recording:', error);
      setIsLoading(false);
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    }
  };

  const processAudioBlob = async (blob) => {
    // [CLAUDE ENHANCEMENT] - This would send to whisper plugin for transcription
    console.log('Audio recorded, size:', blob.size);
    // TODO: Implement actual transcription via API
  };

  // [CLAUDE ENHANCEMENT] - Visual states
  const getButtonStyle = () => {
    if (disabled || !FEATURES.ENABLE_VOICE) {
      return {
        opacity: 0.3,
        cursor: 'not-allowed',
        color: '#9ca3af'
      };
    }
    if (isRecording) {
      return {
        color: '#ef4444',
        animation: 'pulse 1.5s infinite'
      };
    }
    if (!hasPermission) {
      return {
        color: '#f59e0b'
      };
    }
    return {
      color: '#6b7280'
    };
  };

  return (
    <>
      <button
        onClick={handleToggle}
        disabled={disabled || !FEATURES.ENABLE_VOICE || isLoading}
        title={
          !FEATURES.ENABLE_VOICE ? 'Voice input disabled' :
          !hasPermission ? 'Click to enable microphone' :
          isRecording ? 'Stop recording' : 
          'Start recording'
        }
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
          cursor: disabled || !FEATURES.ENABLE_VOICE ? 'not-allowed' : 'pointer',
          transition: 'all 0.2s',
          ...getButtonStyle()
        }}
        onMouseEnter={(e) => {
          if (!disabled && FEATURES.ENABLE_VOICE && hasPermission) {
            e.target.style.background = '#e5e7eb';
          }
        }}
        onMouseLeave={(e) => {
          e.target.style.background = 'transparent';
        }}
      >
        {isLoading ? (
          // [CLAUDE ENHANCEMENT] - Loading spinner
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            style={{ animation: 'spin 1s linear infinite' }}
          >
            <circle
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
              fill="none"
              strokeDasharray="31.4"
              strokeDashoffset="10"
            />
          </svg>
        ) : (
          // [CLAUDE ENHANCEMENT] - Microphone icon
          <svg
            width="16"
            height="16"
            viewBox="0 0 24 24"
            fill={isRecording ? 'currentColor' : 'none'}
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          >
            <path d="M12 1a4 4 0 0 0-4 4v7a4 4 0 0 0 8 0V5a4 4 0 0 0-4-4z"></path>
            <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
            <line x1="12" y1="19" x2="12" y2="23"></line>
            <line x1="8" y1="23" x2="16" y2="23"></line>
          </svg>
        )}
      </button>

      {/* [CLAUDE ENHANCEMENT] - CSS animations */}
      <style>{`
        @keyframes pulse {
          0% {
            transform: scale(1);
          }
          50% {
            transform: scale(1.1);
          }
          100% {
            transform: scale(1);
          }
        }
        
        @keyframes spin {
          from {
            transform: rotate(0deg);
          }
          to {
            transform: rotate(360deg);
          }
        }
      `}</style>
    </>
  );
}