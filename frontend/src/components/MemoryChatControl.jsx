import React, { useState } from 'react';

// ----------------------
// MEMORY CHAT CONTROL (in-chat commands)
// ----------------------
export default function MemoryChatControl({ onCommand }) {
  const [input, setInput] = useState('');

  const handleCommand = async () => {
    if (input.startsWith('/forget')) {
      const id = input.split(' ')[1];
      try {
        await fetch('/memory/forget', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id })
        });
        if (onCommand) onCommand(`🗑️ Forgot memory ${id}`);
      } catch (e) {
        console.error('Forget command failed', e);
      }
    }

    if (input.startsWith('/pin')) {
      // Pinning not implemented fully yet
      if (onCommand) onCommand('📌 Pinning not implemented (placeholder)');
    }

    setInput('');
  };

  return (
    <div className="flex gap-2 mt-2">
      <input
        className="flex-1 p-2 border rounded"
        value={input}
        onChange={e => setInput(e.target.value)}
        placeholder="Type /forget [id] or /pin [id]"
      />
      <button
        onClick={handleCommand}
        className="px-3 py-1 bg-green-500 text-white rounded"
      >
        Run
      </button>
    </div>
  );
}
