import React, { useState, useEffect } from 'react';

export default function ToneSettingsPanel({ onSettingsChange }) {
  const [fluffLevel, setFluffLevel] = useState(2);
  const [toneLevel, setToneLevel] = useState(1);
  const [filterLevel, setFilterLevel] = useState('pg');
  const [showHelp, setShowHelp] = useState(false);

  // Load settings from localStorage on mount
  useEffect(() => {
    const savedFluff = localStorage.getItem('FLUFF_LEVEL');
    const savedTone = localStorage.getItem('TONE_LEVEL');
    const savedFilter = localStorage.getItem('FILTER_LEVEL');

    if (savedFluff !== null) setFluffLevel(parseInt(savedFluff));
    if (savedTone !== null) setToneLevel(parseInt(savedTone));
    if (savedFilter !== null) setFilterLevel(savedFilter);
  }, []);

  // Save settings to localStorage and backend
  const saveSettings = (type, value) => {
    const settings = {
      FLUFF_LEVEL: type === 'fluff' ? value : fluffLevel,
      TONE_LEVEL: type === 'tone' ? value : toneLevel,
      FILTER_LEVEL: type === 'filter' ? value : filterLevel
    };

    // Save to localStorage
    localStorage.setItem('FLUFF_LEVEL', settings.FLUFF_LEVEL);
    localStorage.setItem('TONE_LEVEL', settings.TONE_LEVEL);
    localStorage.setItem('FILTER_LEVEL', settings.FILTER_LEVEL);

    // Save to backend
    fetch('/api/settings/tone', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(settings)
    }).catch(console.error);

    // Notify parent component
    if (onSettingsChange) {
      onSettingsChange(settings);
    }
  };

  // Handle fluff level change
  const handleFluffChange = (value) => {
    setFluffLevel(value);
    saveSettings('fluff', value);
  };

  // Handle tone level change
  const handleToneChange = (value) => {
    setToneLevel(value);
    saveSettings('tone', value);
  };

  // Handle filter level change
  const handleFilterChange = (value) => {
    setFilterLevel(value);
    saveSettings('filter', value);
  };

  // Get descriptions for each level
  const getFluffDescription = (level) => {
    const descriptions = [
      '🎯 Minimal - Just the facts',
      '📝 Concise - Brief and clear',
      '💬 Balanced - Normal detail',
      '📚 Verbose - Extra context'
    ];
    return descriptions[level] || descriptions[2];
  };

  const getToneDescription = (level) => {
    const descriptions = [
      '🎩 Formal - Professional tone',
      '🤝 Neutral - Balanced approach',
      '😊 Friendly - Casual and warm',
      '🎉 Playful - Fun and energetic'
    ];
    return descriptions[level] || descriptions[1];
  };

  const getFilterDescription = (level) => {
    const descriptions = {
      'pg': '👶 PG - Family friendly',
      'teen': '🎮 Teen - Mild content okay',
      'off': '🔓 Off - Unfiltered responses'
    };
    return descriptions[level] || descriptions.pg;
  };

  return (
    <div style={{
      padding: '16px',
      background: '#f8f9fa',
      borderRadius: '12px',
      position: 'relative'
    }}>
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '16px'
      }}>
        <h3 style={{ 
          fontSize: '14px', 
          fontWeight: '600',
          margin: 0,
          color: '#333'
        }}>
          🎛️ Response Settings
        </h3>
        <button
          onClick={() => setShowHelp(!showHelp)}
          style={{
            background: 'transparent',
            border: 'none',
            fontSize: '16px',
            cursor: 'pointer',
            padding: '4px'
          }}
          title="Help"
        >
          ❓
        </button>
      </div>

      {/* Help tooltip */}
      {showHelp && (
        <div style={{
          position: 'absolute',
          top: '50px',
          right: '16px',
          background: 'white',
          border: '1px solid #dee2e6',
          borderRadius: '8px',
          padding: '12px',
          fontSize: '12px',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
          zIndex: 100,
          maxWidth: '300px'
        }}>
          <div style={{ marginBottom: '8px' }}>
            <strong>🎚 Fluff:</strong> Controls response length and detail
          </div>
          <div style={{ marginBottom: '8px' }}>
            <strong>🎛 Tone:</strong> Adjusts personality from formal to playful
          </div>
          <div>
            <strong>🔞 Filter:</strong> Content moderation level
          </div>
        </div>
      )}

      {/* Fluff Level Control */}
      <div style={{ marginBottom: '20px' }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '8px'
        }}>
          <label style={{ 
            fontSize: '13px', 
            fontWeight: '500',
            color: '#555'
          }}>
            🎚 Fluff (Verbosity)
          </label>
          <span style={{
            fontSize: '11px',
            color: '#666',
            fontStyle: 'italic'
          }}>
            {getFluffDescription(fluffLevel)}
          </span>
        </div>
        <div style={{ position: 'relative', padding: '4px 0' }}>
          <input
            type="range"
            min="0"
            max="3"
            value={fluffLevel}
            onChange={(e) => handleFluffChange(parseInt(e.target.value))}
            style={{
              width: '100%',
              appearance: 'none',
              height: '6px',
              borderRadius: '3px',
              background: `linear-gradient(to right, 
                #28a745 0%, 
                #28a745 ${(fluffLevel / 3) * 100}%, 
                #dee2e6 ${(fluffLevel / 3) * 100}%, 
                #dee2e6 100%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            marginTop: '4px'
          }}>
            {[0, 1, 2, 3].map(level => (
              <span 
                key={level}
                style={{ 
                  fontSize: '10px', 
                  color: fluffLevel === level ? '#28a745' : '#999',
                  fontWeight: fluffLevel === level ? 'bold' : 'normal'
                }}
              >
                {level}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Tone Level Control */}
      <div style={{ marginBottom: '20px' }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '8px'
        }}>
          <label style={{ 
            fontSize: '13px', 
            fontWeight: '500',
            color: '#555'
          }}>
            🎛 Tone (Personality)
          </label>
          <span style={{
            fontSize: '11px',
            color: '#666',
            fontStyle: 'italic'
          }}>
            {getToneDescription(toneLevel)}
          </span>
        </div>
        <div style={{ position: 'relative', padding: '4px 0' }}>
          <input
            type="range"
            min="0"
            max="3"
            value={toneLevel}
            onChange={(e) => handleToneChange(parseInt(e.target.value))}
            style={{
              width: '100%',
              appearance: 'none',
              height: '6px',
              borderRadius: '3px',
              background: `linear-gradient(to right, 
                #007bff 0%, 
                #007bff ${(toneLevel / 3) * 100}%, 
                #dee2e6 ${(toneLevel / 3) * 100}%, 
                #dee2e6 100%)`,
              outline: 'none',
              cursor: 'pointer'
            }}
          />
          <div style={{
            display: 'flex',
            justifyContent: 'space-between',
            marginTop: '4px'
          }}>
            {[0, 1, 2, 3].map(level => (
              <span 
                key={level}
                style={{ 
                  fontSize: '10px', 
                  color: toneLevel === level ? '#007bff' : '#999',
                  fontWeight: toneLevel === level ? 'bold' : 'normal'
                }}
              >
                {level}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Filter Level Control */}
      <div style={{ marginBottom: '12px' }}>
        <div style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          marginBottom: '8px'
        }}>
          <label style={{ 
            fontSize: '13px', 
            fontWeight: '500',
            color: '#555'
          }}>
            🔞 Filter (Content)
          </label>
          <span style={{
            fontSize: '11px',
            color: '#666',
            fontStyle: 'italic'
          }}>
            {getFilterDescription(filterLevel)}
          </span>
        </div>
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr 1fr',
          gap: '8px'
        }}>
          {[
            { value: 'pg', label: 'PG', emoji: '👶' },
            { value: 'teen', label: 'Teen', emoji: '🎮' },
            { value: 'off', label: 'Off', emoji: '🔓' }
          ].map(option => (
            <button
              key={option.value}
              onClick={() => handleFilterChange(option.value)}
              style={{
                padding: '8px',
                background: filterLevel === option.value ? '#6c757d' : 'white',
                color: filterLevel === option.value ? 'white' : '#333',
                border: `1px solid ${filterLevel === option.value ? '#6c757d' : '#dee2e6'}`,
                borderRadius: '6px',
                cursor: 'pointer',
                fontSize: '12px',
                fontWeight: filterLevel === option.value ? 'bold' : 'normal',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                gap: '4px'
              }}
              onMouseOver={(e) => {
                if (filterLevel !== option.value) {
                  e.currentTarget.style.background = '#f0f0f0';
                }
              }}
              onMouseOut={(e) => {
                if (filterLevel !== option.value) {
                  e.currentTarget.style.background = 'white';
                }
              }}
            >
              {option.emoji} {option.label}
            </button>
          ))}
        </div>
      </div>

      {/* Current settings summary */}
      <div style={{
        marginTop: '16px',
        padding: '12px',
        background: 'white',
        borderRadius: '8px',
        border: '1px solid #dee2e6'
      }}>
        <div style={{ fontSize: '11px', color: '#666', marginBottom: '8px' }}>
          Active Settings
        </div>
        <div style={{
          display: 'grid',
          gridTemplateColumns: '1fr 1fr 1fr',
          gap: '8px',
          fontSize: '12px'
        }}>
          <div style={{
            padding: '6px',
            background: '#e7f5ff',
            borderRadius: '4px',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '16px' }}>🎚</div>
            <div style={{ fontWeight: '600' }}>Fluff: {fluffLevel}</div>
          </div>
          <div style={{
            padding: '6px',
            background: '#fff3bf',
            borderRadius: '4px',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '16px' }}>🎛</div>
            <div style={{ fontWeight: '600' }}>Tone: {toneLevel}</div>
          </div>
          <div style={{
            padding: '6px',
            background: '#ffe0e0',
            borderRadius: '4px',
            textAlign: 'center'
          }}>
            <div style={{ fontSize: '16px' }}>🔞</div>
            <div style={{ fontWeight: '600' }}>Filter: {filterLevel.toUpperCase()}</div>
          </div>
        </div>
      </div>

      {/* Reset button */}
      <button
        onClick={() => {
          handleFluffChange(2);
          handleToneChange(1);
          handleFilterChange('pg');
        }}
        style={{
          marginTop: '12px',
          width: '100%',
          padding: '8px',
          background: '#6c757d',
          color: 'white',
          border: 'none',
          borderRadius: '6px',
          cursor: 'pointer',
          fontSize: '12px',
          fontWeight: '500',
          transition: 'background 0.2s'
        }}
        onMouseOver={(e) => {
          e.currentTarget.style.background = '#5a6268';
        }}
        onMouseOut={(e) => {
          e.currentTarget.style.background = '#6c757d';
        }}
      >
        🔄 Reset to Defaults
      </button>
    </div>
  );
}