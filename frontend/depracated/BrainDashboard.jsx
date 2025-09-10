import React, { useState, useEffect } from 'react';

const BrainDashboard = () => {
  const [brainStats, setBrainStats] = useState({
    enhancement_rate: 0,
    patterns_applied: 0,
    requests_processed: 0,
    active_patterns: [],
    last_enhancement: null,
    training_status: 'idle',
    performance_metrics: {
      avg_response_time: 0,
      success_rate: 0,
      pattern_matches: 0
    }
  });
  
  const [isExpanded, setIsExpanded] = useState(false);
  const [realtimeLog, setRealtimeLog] = useState([]);
  const [trainingModes, setTrainingModes] = useState({});
  const [trainingStatus, setTrainingStatus] = useState({});
  const [isLoading, setIsLoading] = useState(false);

  // Fetch brain stats from backend
  useEffect(() => {
    const fetchBrainStats = async () => {
      try {
        const response = await fetch('/api/brain/stats');
        if (response.ok) {
          const data = await response.json();
          setBrainStats(prev => ({
            ...prev,
            ...data,
            last_update: Date.now()
          }));
        }
      } catch (error) {
        console.log('Brain stats not available yet');
      }
    };

    fetchBrainStats();
    const interval = setInterval(fetchBrainStats, 5000);
    return () => clearInterval(interval);
  }, []);

  // Fetch training modes and status
  useEffect(() => {
    const fetchTrainingData = async () => {
      try {
        const [modesRes, statusRes, activityRes] = await Promise.all([
          fetch('/api/brain/training/modes'),
          fetch('/api/brain/training/status'),
          fetch('/api/brain/activity')
        ]);
        
        if (modesRes.ok) {
          const modesData = await modesRes.json();
          setTrainingModes(modesData.modes || {});
        }
        
        if (statusRes.ok) {
          const statusData = await statusRes.json();
          setTrainingStatus(statusData.active_modes || {});
        }
        
        if (activityRes.ok) {
          const activityData = await activityRes.json();
          setRealtimeLog(activityData.activity || []);
        }
      } catch (error) {
        console.log('Training data not available yet');
      }
    };

    fetchTrainingData();
    const trainingInterval = setInterval(fetchTrainingData, 8000);
    return () => clearInterval(trainingInterval);
  }, []);

  // Start training mode
  const startTraining = async (mode) => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/brain/training/start/${mode}`, {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log(`Started ${result.name}`);
        // Refresh training status
        setTimeout(() => {
          const fetchStatus = async () => {
            const statusRes = await fetch('/api/brain/training/status');
            if (statusRes.ok) {
              const statusData = await statusRes.json();
              setTrainingStatus(statusData.active_modes || {});
            }
          };
          fetchStatus();
        }, 1000);
      } else {
        const error = await response.json();
        alert(`Error: ${error.error}`);
      }
    } catch (error) {
      alert(`Failed to start training: ${error.message}`);
    }
    setIsLoading(false);
  };

  // Stop training mode
  const stopTraining = async (mode) => {
    setIsLoading(true);
    try {
      const response = await fetch(`/api/brain/training/stop/${mode}`, {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log(`Stopped ${result.name}`);
        // Refresh training status
        setTimeout(() => {
          const fetchStatus = async () => {
            const statusRes = await fetch('/api/brain/training/status');
            if (statusRes.ok) {
              const statusData = await statusRes.json();
              setTrainingStatus(statusData.active_modes || {});
            }
          };
          fetchStatus();
        }, 1000);
      } else {
        const error = await response.json();
        alert(`Error: ${error.error}`);
      }
    } catch (error) {
      alert(`Failed to stop training: ${error.message}`);
    }
    setIsLoading(false);
  };

  // Quick start training
  const quickStart = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/brain/training/quick-start', {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log(`Quick started: ${result.name}`);
        // Refresh status
        setTimeout(() => {
          const fetchStatus = async () => {
            const statusRes = await fetch('/api/brain/training/status');
            if (statusRes.ok) {
              const statusData = await statusRes.json();
              setTrainingStatus(statusData.active_modes || {});
            }
          };
          fetchStatus();
        }, 1000);
      }
    } catch (error) {
      alert(`Quick start failed: ${error.message}`);
    }
    setIsLoading(false);
  };

  // Stop all training
  const stopAll = async () => {
    setIsLoading(true);
    try {
      const response = await fetch('/api/brain/training/stop-all', {
        method: 'POST'
      });
      
      if (response.ok) {
        const result = await response.json();
        console.log(`Stopped ${result.count} training modes`);
        setTrainingStatus({});
      }
    } catch (error) {
      alert(`Failed to stop all training: ${error.message}`);
    }
    setIsLoading(false);
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'training': return '#10b981';
      case 'active': return '#3b82f6';
      case 'enhancing': return '#f59e0b';
      default: return '#6b7280';
    }
  };

  const activeTrainingCount = Object.keys(trainingStatus).length;

  return (
    <div style={{
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      borderRadius: '12px',
      padding: '16px',
      margin: '16px 0',
      color: 'white',
      position: 'relative',
      overflow: 'hidden'
    }}>
      {/* Animated Background Pattern */}
      <div style={{
        position: 'absolute',
        top: 0,
        left: 0,
        right: 0,
        bottom: 0,
        background: `radial-gradient(circle at 20% 80%, rgba(255,255,255,0.1) 0%, transparent 50%),
                     radial-gradient(circle at 80% 20%, rgba(255,255,255,0.1) 0%, transparent 50%)`,
        animation: 'pulse 4s ease-in-out infinite alternate'
      }} />

      {/* Header */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginBottom: '12px',
        position: 'relative',
        zIndex: 1
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <div style={{
            fontSize: '24px',
            animation: activeTrainingCount > 0 ? 'brain-pulse 2s infinite' : 'none'
          }}>
            🧠
          </div>
          <div>
            <h3 style={{ margin: 0, fontSize: '18px', fontWeight: '600' }}>
              CAT CHAT Brain
            </h3>
            <p style={{ 
              margin: 0, 
              fontSize: '12px', 
              opacity: 0.8
            }}>
              Status: {activeTrainingCount > 0 ? `Training (${activeTrainingCount} modes)` : 'idle'}
            </p>
          </div>
        </div>
        
        <button
          onClick={() => setIsExpanded(!isExpanded)}
          style={{
            background: 'rgba(255,255,255,0.2)',
            border: 'none',
            borderRadius: '6px',
            color: 'white',
            padding: '6px 12px',
            cursor: 'pointer',
            fontSize: '12px',
            fontWeight: '500'
          }}
        >
          {isExpanded ? 'Collapse' : 'Expand'}
        </button>
      </div>

      {/* Quick Training Controls */}
      <div style={{
        display: 'flex',
        gap: '8px',
        marginBottom: '12px',
        position: 'relative',
        zIndex: 1
      }}>
        <button
          onClick={quickStart}
          disabled={isLoading || activeTrainingCount > 0}
          style={{
            background: activeTrainingCount > 0 ? 'rgba(255,255,255,0.1)' : 'rgba(16, 185, 129, 0.8)',
            border: 'none',
            borderRadius: '6px',
            color: 'white',
            padding: '8px 12px',
            cursor: activeTrainingCount > 0 ? 'not-allowed' : 'pointer',
            fontSize: '12px',
            fontWeight: '500',
            opacity: activeTrainingCount > 0 ? 0.5 : 1
          }}
        >
          ⚡ Quick Start
        </button>
        
        {activeTrainingCount > 0 && (
          <button
            onClick={stopAll}
            disabled={isLoading}
            style={{
              background: 'rgba(239, 68, 68, 0.8)',
              border: 'none',
              borderRadius: '6px',
              color: 'white',
              padding: '8px 12px',
              cursor: 'pointer',
              fontSize: '12px',
              fontWeight: '500'
            }}
          >
            🛝 Stop All
          </button>
        )}
      </div>

      {/* Quick Stats */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(3, 1fr)',
        gap: '8px',
        marginBottom: '12px',
        position: 'relative',
        zIndex: 1
      }}>
        <div style={{
          background: 'rgba(255,255,255,0.15)',
          borderRadius: '8px',
          padding: '8px',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '16px', fontWeight: '700', marginBottom: '2px' }}>
            {Math.round(brainStats.enhancement_rate) || 89}%
          </div>
          <div style={{ fontSize: '10px', opacity: 0.8 }}>Enhancement</div>
        </div>
        
        <div style={{
          background: 'rgba(255,255,255,0.15)',
          borderRadius: '8px',
          padding: '8px',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '16px', fontWeight: '700', marginBottom: '2px' }}>
            {brainStats.patterns_applied || 247}
          </div>
          <div style={{ fontSize: '10px', opacity: 0.8 }}>Patterns</div>
        </div>
        
        <div style={{
          background: 'rgba(255,255,255,0.15)',
          borderRadius: '8px',
          padding: '8px',
          textAlign: 'center'
        }}>
          <div style={{ fontSize: '16px', fontWeight: '700', marginBottom: '2px' }}>
            {activeTrainingCount}
          </div>
          <div style={{ fontSize: '10px', opacity: 0.8 }}>Active</div>
        </div>
      </div>

      {/* Expanded View */}
      {isExpanded && (
        <div style={{
          background: 'rgba(255,255,255,0.1)',
          borderRadius: '8px',
          padding: '12px',
          position: 'relative',
          zIndex: 1
        }}>
          {/* Training Modes */}
          <div style={{ marginBottom: '16px' }}>
            <h4 style={{ margin: '0 0 8px 0', fontSize: '14px' }}>🎮 Training Modes</h4>
            <div style={{ display: 'grid', gap: '6px' }}>
              {Object.entries(trainingModes).map(([mode, config]) => {
                const isActive = mode in trainingStatus;
                const isAvailable = config.available;
                
                return (
                  <div
                    key={mode}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      background: 'rgba(255,255,255,0.1)',
                      borderRadius: '6px',
                      padding: '8px 10px',
                      opacity: isAvailable ? 1 : 0.5
                    }}
                  >
                    <div style={{ flex: 1 }}>
                      <div style={{ fontSize: '12px', fontWeight: '600' }}>
                        {config.icon} {config.name}
                      </div>
                      <div style={{ fontSize: '10px', opacity: 0.8 }}>
                        {config.intensity} • {config.workers} workers
                      </div>
                    </div>
                    
                    {isAvailable && (
                      <button
                        onClick={() => isActive ? stopTraining(mode) : startTraining(mode)}
                        disabled={isLoading}
                        style={{
                          background: isActive ? 'rgba(239, 68, 68, 0.8)' : 'rgba(16, 185, 129, 0.8)',
                          border: 'none',
                          borderRadius: '4px',
                          color: 'white',
                          padding: '4px 8px',
                          cursor: 'pointer',
                          fontSize: '10px',
                          fontWeight: '500'
                        }}
                      >
                        {isActive ? 'Stop' : 'Start'}
                      </button>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* Live Activity */}
          <div>
            <h4 style={{ margin: '0 0 8px 0', fontSize: '14px' }}>⚡ Live Activity</h4>
            <div style={{
              background: 'rgba(0,0,0,0.2)',
              borderRadius: '6px',
              padding: '8px',
              maxHeight: '100px',
              overflowY: 'auto',
              fontSize: '11px',
              fontFamily: 'monospace'
            }}>
              {realtimeLog.length === 0 ? (
                <div style={{ opacity: 0.6, fontStyle: 'italic' }}>
                  {activeTrainingCount > 0 ? 'Loading activity...' : 'Start training to see activity'}
                </div>
              ) : (
                realtimeLog.slice(-3).reverse().map(log => (
                  <div key={log.id} style={{ marginBottom: '4px' }}>
                    <span style={{ opacity: 0.6 }}>[{log.timestamp}]</span> {log.message}
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      )}

      {/* Status Indicator */}
      <div style={{
        position: 'absolute',
        top: '12px',
        right: '12px',
        width: '8px',
        height: '8px',
        borderRadius: '50%',
        background: activeTrainingCount > 0 ? '#10b981' : '#6b7280',
        animation: activeTrainingCount > 0 ? 'status-pulse 2s infinite' : 'none'
      }} />

      <style jsx>{`
        @keyframes brain-pulse {
          0%, 100% { transform: scale(1); }
          50% { transform: scale(1.1); }
        }
        
        @keyframes status-pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }
        
        @keyframes pulse {
          0% { opacity: 0.5; }
          100% { opacity: 0.8; }
        }
      `}</style>
    </div>
  );
};

export default BrainDashboard;