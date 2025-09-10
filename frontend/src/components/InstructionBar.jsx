
import React, { useState } from 'react';

export default function InstructionBar() {
  const [instruction, setInstruction] = useState('');
  const [status, setStatus] = useState('');

  const saveInstruction = async () => {
    if (!instruction) return;
    try {
      const payload = {
        data: JSON.stringify({
          folder_map: { injected: instruction }
        })
      };
      const res = await fetch('/inject-memory', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer CATCHATPRO2025'
        },
        body: JSON.stringify(payload)
      });
      const result = await res.json();
      if (result.status) {
        setStatus(result.status);
        setInstruction('');
      } else {
        setStatus('Error: ' + JSON.stringify(result));
      }
    } catch (e) {
      setStatus('Error: ' + e.message);
    }
  };

  return (
    <div className="p-4 bg-white rounded-xl shadow-md space-y-2">
      <h3 className="font-bold mb-2">📝 Instruction Memory</h3>
      <input
        type="text"
        value={instruction}
        onChange={(e) => setInstruction(e.target.value)}
        className="p-2 border rounded w-full"
        placeholder="Type instruction to inject into memory"
      />
      <button
        onClick={saveInstruction}
        className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
      >
        Save
      </button>
      {status && (
        <p className="text-xs text-gray-500">{status}</p>
      )}
    </div>
  );
}
