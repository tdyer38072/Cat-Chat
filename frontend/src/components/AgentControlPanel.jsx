
import React, { useEffect, useState } from "react";

export default function AgentControlPanel() {
  const [bots, setBots] = useState({});
  const [logs, setLogs] = useState({});

  useEffect(() => {
    fetch("/bot_registry.json")
      .then(res => res.json())
      .then(data => setBots(data.bots || {}));
  }, []);

  const toggleBot = (botName) => {
    const updated = { ...bots };
    updated[botName].enabled = !updated[botName].enabled;
    setBots(updated);
    saveRegistry(updated);
  };

  const saveRegistry = async (updatedBots) => {
    await fetch("/save-bot-registry", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ bots: updatedBots })
    });
  };

  const runBotNow = async (botName) => {
    await fetch("/run-bot?name=" + botName);
    alert("Triggered " + botName);
  };

  const loadLog = async (botName) => {
    const res = await fetch("/logs/" + botName + ".py.log");
    const text = await res.text();
    setLogs(prev => ({ ...prev, [botName]: text }));
  };

  return (
    <div>
      <h2>Agent Bot Control Panel</h2>
      {Object.entries(bots || {}).map(([botName, cfg]) => (
        <div key={botName} style={{ border: "1px solid #ccc", marginBottom: "10px", padding: "10px" }}>
          <strong>{botName}</strong> - Enabled: <input type="checkbox" checked={cfg.enabled} onChange={() => toggleBot(botName)} />
          <button onClick={() => runBotNow(botName)}>Run Now</button>
          <button onClick={() => loadLog(botName)}>Show Log</button>
          {logs[botName] && <pre>{logs[botName]}</pre>}
        </div>
      ))}
    </div>
  );
}
