
import React, { useEffect, useState } from 'react';

const FireLaneModal = ({ onClose }) => {
  const [lanes, setLanes] = useState([]);
  const [tier, setTier] = useState('lite');
  const [status, setStatus] = useState('');

  useEffect(() => {
    const storedTier = localStorage.getItem('tier') || 'lite';
    setTier(storedTier);

    fetch('/flamewriter_ui_config')
      .then(res => res.json())
      .then(data => {
        setLanes(data.firelanes || []);
      })
      .catch(err => {
        console.error("Failed to load firelane config:", err);
        setStatus('Failed to load firelane config.');
      });
  }, []);

  const runLane = async (lane) => {
    const token = localStorage.getItem('access_token') || 'CATCHATPRO2025';
    setStatus('Running firelane...');
    try {
      const res = await fetch('/run-firelane', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({
          steps: lane.steps,
          access_tokens: token
        })
      });
      const result = await res.json();
      setStatus('✅ Firelane executed.');
      console.log('Firelane result:', result);
    } catch (e) {
      setStatus('❌ Error running firelane: ' + e.message);
    }
  };

  return (
    <div className="p-4 bg-white rounded-xl shadow-md text-sm overflow-y-auto max-h-[400px] text-gray-900">
      <h3 className="font-bold mb-2">🔥 Firelane Installer</h3>
      {status && <p className="text-sm text-gray-600 mb-2">{status}</p>}
      {lanes.map((lane, i) => (
        <div key={i} className="mb-3">
          <div className="font-semibold">{lane.name}</div>
          <p className="text-sm text-gray-700">{lane.description}</p>
          <button
            onClick={() => runLane(lane)}
            className="mt-1 px-3 py-1 bg-orange-600 text-white rounded hover:bg-orange-700"
          >
            Run Firelane
          </button>
        </div>
      ))}
      <button onClick={onClose} className="mt-4 text-blue-500 underline">Close</button>
    </div>
  );
};

export default FireLaneModal;
