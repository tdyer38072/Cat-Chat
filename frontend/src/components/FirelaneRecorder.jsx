import React, { useState } from 'react';

export default function FirelaneRecorder() {
  const [recording, setRecording] = useState(false);
  const [steps, setSteps] = useState([]);
  const [name, setName] = useState('');
  const [stealth, setStealth] = useState(false);

  const toggleRecording = () => {
    setRecording(!recording);
    if (!recording) setSteps([]);
  };

  const addStep = () => {
    const step = prompt("Enter step name (e.g., summarize_clipboard):");
    if (step) setSteps(prev => [...prev, step]);
  };

  const saveFirelane = async () => {
    try {
      const res = await fetch('/record-firelane', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer CATCHATPRO2025'
        },
        body: JSON.stringify({ name, steps })
      });
      const json = await res.json();
      alert('✅ Saved: ' + json.status);
    } catch (e) {
      console.error('❌ Save failed', e);
      alert('Save failed');
    }
  };
  const runFirelane = async () => {
    try {
      const endpoint = stealth ? '/run-firelane-silent' : '/run-firelane';
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer CATCHATPRO2025'
        },
        body: JSON.stringify({ steps })
      });
      const result = await res.json();
      alert('✅ Firelane ran. See memory for output.');
      console.log('Result:', result);
    } catch (e) {
      alert('❌ Error running firelane: ' + e.message);
    }
  };

  const exportFirelane = () => {
    const blob = new Blob([JSON.stringify({ name, steps }, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = name + ".firelane.json";
    link.click();
  };

  const importFirelane = (e) => {
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = (ev) => {
      const data = JSON.parse(ev.target.result);
      setName(data.name || '');
      setSteps(data.steps || []);
    };
    reader.readAsText(file);
  };

  return (
    <div style={{ padding: '1rem', fontSize: '14px', background: '#fff', color: '#222' }}>
      <h3>📝 Firelane Recorder</h3>
      <button onClick={toggleRecording} style={{ marginRight: '1rem' }}>
        {recording ? '🛑 Stop Recording' : '▶️ Start Recording'}
      </button>
      <button onClick={addStep} disabled={!recording}>➕ Add Step</button>
      <label style={{ marginLeft: '1rem' }}>
        <input type="checkbox" checked={stealth} onChange={() => setStealth(!stealth)} />
        Stealth Mode
      </label>
      <br />
      <input
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Name your firelane"
        style={{ marginTop: '1rem', marginRight: '1rem', padding: '4px' }}
      />
      <button onClick={saveFirelane} disabled={!name || steps.length === 0}>💾 Save</button>
      <button onClick={runFirelane} disabled={steps.length === 0}>🚀 Run</button>
      <button onClick={exportFirelane} disabled={steps.length === 0}>📤 Export</button>
      <label style={{ marginLeft: '1rem' }}>
        📥 Import
        <input type="file" accept=".json" onChange={importFirelane} style={{ display: 'inline', marginLeft: '0.5rem' }} />
      </label>
      {steps.length > 0 && (
        <div style={{ marginTop: '1rem' }}>
          <strong>Steps:</strong>
          <pre style={{ whiteSpace: 'pre-wrap' }}>{JSON.stringify(steps, null, 2)}</pre>
        </div>
      )}
    </div>
  );
}
