
import { useEffect, useState } from 'react';

export default function useChatMemory(laneId = 'default') {
  const storageKey = `chat_history::${laneId}`;
  const [messages, setMessages] = useState([]);

  useEffect(() => {
    const saved = localStorage.getItem(storageKey);
    if (saved) {
      try {
        const parsed = JSON.parse(saved);
        if (Array.isArray(parsed)) {
          setMessages(parsed);
        }
      } catch (e) {
        console.warn('Failed to parse chat memory:', e);
      }
    }
  }, [storageKey]);

  function addMessage(message) {
    setMessages(prev => {
      const updated = [...prev, message];
      localStorage.setItem(storageKey, JSON.stringify(updated));
      return updated;
    });
  }

  function clearMessages() {
    localStorage.removeItem(storageKey);
    setMessages([]);
  }

  return {
    messages,
    addMessage,
    clearMessages
  };
}
