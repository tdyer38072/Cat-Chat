// [CLAUDE ENHANCEMENT] - Brain Status Indicator Component
import React, { useState, useEffect } from 'react';
import { api } from '../api/client.jsx';

export default function BrainStatusIndicator() {
  const [brainStats, setBrainStats] = useState({
    status: 'checking',
    requests: 0,
    enhancements: 0,
    success_rate: 0,
    last_activity: null
  });
  
  const [isOnline, setIsOnline] = useState(false);
  
  useEffect(() => {
    checkBrainStatus();
    const interval = setInterval(checkBrainStatus, 10000); // Check every 10 seconds
    
    return () => clearInterval(interval);
  }, []);
  
  const checkBrainStatus = async () => {
    try {
      // Test brain with simple request
      const testResponse = await api.sendMessage('Hello brain test', { 
        task_type: 'test',
        brain_test: true 
      });
      
      setIsOnline(true);
      setBrainStats(prev => ({
        ...prev,
        status: 'active',
        requests: prev.requests + 1,
        enhancements: prev.enhancements + (testResponse.enhanced_by_brain ? 1 : 0),
        success_rate: ((prev.enhancements + (testResponse.enhanced_by_brain ? 1 : 0)) / (prev.requests + 1)) * 100,
        last_activity: new Date().toLocaleTimeString()
      }));
      
    } catch (error) {
      setIsOnline(false);
      setBrainStats(prev => ({ ...prev, status: 'offline' }));
    }
  };
  
  const getStatusColor = () => {
    if (!isOnline) return '#ef4444'; // red
    if (brainStats.success_rate >= 80) return '#10b981'; // green
    if (brainStats.success_rate >= 50) return '#f59e0b'; // yellow
    return '#6b7280'; // gray
  };
  
  const getStatusText = () => {
    if (!isOnline) return 'Offline';
    if (brainStats.success_rate >= 80) return 'Excellent';
    if (brainStats.success_rate >= 50) return 'Good';
    return 'Learning';
  };
  
  return (
    <div style={{
      position: 'fixed',
      top: '1rem',
      right: '1rem',
      background: 'rgba(255, 255, 255, 0.95)',
      backdropFilter: 'blur(10px)',
      border: '1px solid #e5e7eb',
      borderRadius: '0.75rem',
      padding: '0.75rem 1rem',
      boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
      fontSize: '0.875rem',
      minWidth: '200px',
      zIndex: 1000
    }}>
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        marginBottom: '0.5rem'
      }}>
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem'
        }}>
          <div style={{
            width: '8px',
            height: '8px',
            borderRadius: '50%',
            backgroundColor: getStatusColor(),
            animation: isOnline ? 'pulse 2s infinite' : 'none'
          }}></div>
          <span style={{ fontWeight: '600' }}>🧠 CAT CHAT Brain</span>
        </div>
        <span style={{
          color: getStatusColor(),
          fontWeight: '500',
          fontSize: '0.75rem'
        }}>
          {getStatusText()}
        </span>
      </div>
      
      {isOnline && (
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: '0.5rem',
          fontSize: '0.75rem',
          color: '#6b7280'
        }}>
          <div>
            <span>Requests:</span>
            <span style={{ fontWeight: '500', marginLeft: '0.25rem' }}>
              {brainStats.requests}
            </span>
          </div>
          <div>
            <span>Enhanced:</span>
            <span style={{ fontWeight: '500', marginLeft: '0.25rem' }}>
              {brainStats.enhancements}
            </span>
          </div>
          <div style={{ gridColumn: '1 / -1' }}>
            <span>Success Rate:</span>
            <span style={{ 
              fontWeight: '600', 
              marginLeft: '0.25rem',
              color: getStatusColor()
            }}>
              {brainStats.success_rate.toFixed(1)}%
            </span>
          </div>
          {brainStats.last_activity && (
            <div style={{ gridColumn: '1 / -1', fontSize: '0.7rem' }}>
              Last: {brainStats.last_activity}
            </div>
          )}
        </div>
      )}
      
      {!isOnline && (
        <div style={{
          color: '#ef4444',
          fontSize: '0.75rem',
          textAlign: 'center'
        }}>
          Brain system offline
        </div>
      )}
      
      <style>{`
        @keyframes pulse {
          0%, 100% {
            opacity: 1;
          }
          50% {
            opacity: 0.5;
          }
        }
      `}</style>
    </div>
  );
}