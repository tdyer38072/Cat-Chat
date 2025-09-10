
import React, { useEffect, useState } from 'react';

const PingGuardian = () => {
  const [retries, setRetries] = useState(0);
  const [fail, setFail] = useState(false);

  useEffect(() => {
    const checkBackend = async () => {
      try {
        const res = await fetch(`${window.backendURL}/ping`);
        if (!res.ok) throw new Error("Ping failed");
        localStorage.setItem('cc_reboot_count', 0);
      } catch (err) {
        let count = parseInt(localStorage.getItem('cc_reboot_count') || '0') + 1;
        localStorage.setItem('cc_reboot_count', count);
        setRetries(count);
        setFail(true);
      }
    };
    checkBackend();
  }, []);

  const handleRelaunch = () => {
    window.location.href = 'restart_cat_chat.bat'; // triggers full reboot
  };

  return fail ? (
    <div style={{ background: '#220', padding: '1rem', color: '#ffccaa' }}>
      <h3>⚠️ Backend not responding</h3>
      <p>CAT CHAT couldn't reach the backend at <code>{window.backendURL}</code></p>
      <button onClick={handleRelaunch}>🔁 Relaunch CAT CHAT</button>
      {retries >= 2 && (
        <div style={{ marginTop: '1rem', color: '#ffaaaa' }}>
          🧠 Still having trouble? Ask the <strong>CAT CHAT Helper</strong> for assistance.
        </div>
      )}
    </div>
  ) : null;
};

export default PingGuardian;
