import { useState, useRef, useCallback } from 'react';

/**
 * Enhanced Voice Conversation Hook for CAT CHAT
 * Builds on existing Whisper functionality with full conversation support
 */
export default function useVoiceConversation(persona_id = 'daemon_girl', user_id = 'default') {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [isPlaying, setIsPlaying] = useState(false);
  const [conversation, setConversation] = useState([]);
  const [voiceSettings, setVoiceSettings] = useState({
    tts_method: 'auto', // auto, elevenlabs, builtin
    voice_id: 'default'
  });
  
  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);
  const audioRef = useRef(null);
  const sessionIdRef = useRef(`voice_session_${Date.now()}`);

  // Start voice recording
  const startRecording = useCallback(async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      chunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) chunksRef.current.push(e.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        await processVoiceInput();
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (err) {
      console.error('Voice recording failed:', err);
    }
  }, []);

  // Stop voice recording
  const stopRecording = useCallback(() => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  }, []);

  // Process voice input through full conversation pipeline
  const processVoiceInput = useCallback(async () => {
    if (chunksRef.current.length === 0) return;

    setIsProcessing(true);
    
    try {
      const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
      const formData = new FormData();
      formData.append('audio', blob);
      formData.append('session_id', sessionIdRef.current);
      formData.append('persona_id', persona_id);
      formData.append('user_id', user_id);

      const response = await fetch('/api/voice/conversation', {
        method: 'POST',
        body: formData
      });

      const data = await response.json();
      
      if (data.success) {
        // Add conversation turn to history
        const conversationTurn = {
          id: Date.now(),
          timestamp: new Date().toISOString(),
          user_message: data.transcript,
          ai_response: data.ai_response,
          audio_url: data.audio_url,
          tts_method: data.tts_method
        };
        
        setConversation(prev => [...prev, conversationTurn]);

        // Play AI response audio if available
        if (data.audio_url) {
          await playAudioResponse(data.audio_url);
        }
      } else {
        console.error('Voice conversation failed:', data.error);
      }
    } catch (err) {
      console.error('Voice processing error:', err);
    } finally {
      setIsProcessing(false);
    }
  }, [persona_id, user_id]);

  // Play AI response audio
  const playAudioResponse = useCallback(async (audioUrl) => {
    try {
      if (audioRef.current) {
        audioRef.current.pause();
      }

      audioRef.current = new Audio(audioUrl);
      setIsPlaying(true);

      audioRef.current.onended = () => {
        setIsPlaying(false);
      };

      audioRef.current.onerror = () => {
        console.error('Audio playback failed');
        setIsPlaying(false);
      };

      await audioRef.current.play();
    } catch (err) {
      console.error('Audio playback error:', err);
      setIsPlaying(false);
    }
  }, []);

  // Send text for TTS only
  const synthesizeSpeech = useCallback(async (text) => {
    try {
      const response = await fetch('/api/voice/synthesize', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          text: text,
          persona_id: persona_id,
          session_id: sessionIdRef.current
        })
      });

      const data = await response.json();
      
      if (data.success && data.audio_url) {
        await playAudioResponse(data.audio_url);
        return data.audio_url;
      }
    } catch (err) {
      console.error('Speech synthesis error:', err);
    }
    return null;
  }, [persona_id, playAudioResponse]);

  // Check voice system health
  const checkVoiceHealth = useCallback(async () => {
    try {
      const response = await fetch('/api/voice/health');
      const data = await response.json();
      return data;
    } catch (err) {
      console.error('Voice health check failed:', err);
      return { status: 'error', error: err.message };
    }
  }, []);

  // Get available voices
  const getAvailableVoices = useCallback(async () => {
    try {
      const response = await fetch('/api/voice/voices');
      const data = await response.json();
      return data.success ? data.voices : null;
    } catch (err) {
      console.error('Failed to get voices:', err);
      return null;
    }
  }, []);

  // Toggle recording
  const toggleRecording = useCallback(() => {
    if (isRecording) {
      stopRecording();
    } else {
      startRecording();
    }
  }, [isRecording, startRecording, stopRecording]);

  // Clear conversation history
  const clearConversation = useCallback(() => {
    setConversation([]);
    sessionIdRef.current = `voice_session_${Date.now()}`;
  }, []);

  // Stop any playing audio
  const stopAudio = useCallback(() => {
    if (audioRef.current) {
      audioRef.current.pause();
      setIsPlaying(false);
    }
  }, []);

  return {
    // State
    isRecording,
    isProcessing,
    isPlaying,
    conversation,
    voiceSettings,
    
    // Actions
    startRecording,
    stopRecording,
    toggleRecording,
    synthesizeSpeech,
    clearConversation,
    stopAudio,
    setVoiceSettings,
    
    // Utilities
    checkVoiceHealth,
    getAvailableVoices,
    
    // Session info
    sessionId: sessionIdRef.current
  };
}
