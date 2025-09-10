
import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

export default function MemoryVault() {
  const [memory, setMemory] = useState({ folder_map: {}, bots: {}, commands: {} });

  useEffect(() => {
    async function fetchMemory() {
      try {
        const res = await fetch('/memory', {
          headers: { Authorization: 'Bearer CATCHATPRO2025' }
        });
        const data = await res.json();
        setMemory(data);
      } catch (e) {
        console.error('Failed to load memory', e);
      }
    }
    fetchMemory();
  }, []);

  return (
    <div className="p-4 bg-white rounded-xl shadow-md text-sm overflow-y-auto max-h-[400px] text-gray-800">
      <h3 className="font-bold mb-3 text-black">🗂️ Memory Vault</h3>

      <div className="mb-3">
        <h4 className="font-semibold">📁 Folders</h4>
        <ul className="list-disc list-inside">
          {Object.keys(memory.folder_map).map((k) => (
            <li key={k}><b>{k}</b>: {memory.folder_map[k]}</li>
          ))}
        </ul>
      </div>

      <div className="mb-3">
        <h4 className="font-semibold">🤖 Bots</h4>
        <ul className="list-disc list-inside">
          {Object.keys(memory.bots).map((k) => (
            <li key={k}><b>{k}</b>: {JSON.stringify(memory.bots[k])}</li>
          ))}
        </ul>
      </div>

      <div className="mb-3">
        <h4 className="font-semibold">🧠 Commands</h4>
        <ul className="list-disc list-inside">
          {Object.keys(memory.commands).map((k) => (
            <li key={k}><b>{k}</b>: {JSON.stringify(memory.commands[k])}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
