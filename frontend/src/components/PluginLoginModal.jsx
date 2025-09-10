
import React, { useState, useEffect } from 'react';

export default function PluginLoginModal({ plugin, onClose, onSave }) {
  const [token, setToken] = useState('');
  const [connected, setConnected] = useState(false);
  const [showToken, setShowToken] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem(plugin.storageKey);
    if (saved) {
      setToken(saved);
      setConnected(true);
    }
  }, [plugin.storageKey]);

  const handleSave = () => {
    localStorage.setItem(plugin.storageKey, token);
    setConnected(true);
    onSave && onSave();
    onClose();
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0,
      left: 0,
      height: '100vh',
      width: '100vw',
      background: 'rgba(0,0,0,0.5)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 9999
    }}>
      <div style={{
        background: '#fff',
        padding: '2rem',
        borderRadius: '8px',
        width: '320px',
        boxShadow: '0 2px 8px rgba(0,0,0,0.3)'
      }}>
        <h3 style={{ marginBottom: '1rem' }}>Connect {plugin.label}</h3>
        <input
          type={showToken ? "text" : "password"}
          placeholder="Paste your API key..."
          value={token}
          onChange={e => setToken(e.target.value)}
          style={{
            width: '100%',
            padding: '10px',
            border: '1px solid #ccc',
            borderRadius: '4px',
            marginBottom: '1rem'
          }}
        />
        <div style={{ marginBottom: '1rem', fontSize: '12px', color: '#555' }}>
          <label>
            <input type="checkbox" checked={showToken} onChange={() => setShowToken(!showToken)} />
            {' '}Show key
          </label>
        </div>
        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.5rem' }}>
          <button onClick={onClose} style={{ padding: '6px 12px' }}>Cancel</button>
          <button onClick={handleSave} style={{ padding: '6px 12px', background: '#3399ff', color: '#fff', border: 'none', borderRadius: '4px' }}>
            {connected ? '✅ Connected' : 'Save'}
          </button>
        </div>
      </div>
    </div>
  );
}
