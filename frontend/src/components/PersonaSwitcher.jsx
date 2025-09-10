import React, { useState, useEffect } from 'react';
import personas from '../data/personas.json';

export default function PersonaSwitcher({ onSwitch, userTier = 'free' }) {
  const [activePersona, setActivePersona] = useState('assistant');
  const [showTooltip, setShowTooltip] = useState(null);
  const [showUpgradeModal, setShowUpgradeModal] = useState(false);

  // Load active persona from localStorage on mount
  useEffect(() => {
    const stored = localStorage.getItem('ACTIVE_PERSONA');
    if (stored && personas.personas[stored]) {
      setActivePersona(stored);
    }
  }, []);

  // Get tier limits
  const getTierLimit = () => {
    switch(userTier) {
      case 'free':
      case 'lite':
        return 3;
      case 'pro':
        return 7;
      case 'agency':
        return Object.keys(personas.personas).length;
      default:
        return 3;
    }
  };

  // Check if persona is locked
  const isPersonaLocked = (personaIndex) => {
    return personaIndex >= getTierLimit();
  };

  // Handle persona selection
  const handlePersonaSelect = (personaId, index) => {
    if (isPersonaLocked(index)) {
      setShowUpgradeModal(true);
      return;
    }

    // Update state and localStorage
    setActivePersona(personaId);
    localStorage.setItem('ACTIVE_PERSONA', personaId);
    
    // Notify parent component
    if (onSwitch) {
      const persona = personas.personas[personaId];
      onSwitch({
        id: personaId,
        ...persona,
        message: `Switched to ${persona.name}! ${persona.emoji_bank[0] || '✨'}`
      });
    }

    // Store in backend settings
    fetch('/api/settings/persona', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ active_persona: personaId })
    }).catch(console.error);
  };

  // Check if Claude is needed but missing
  const checkClaudeRequirement = (persona) => {
    const needsClaude = persona.preferred_model?.includes('claude');
    const hasClaudeKey = localStorage.getItem('CLAUDE_API_KEY');
    
    if (needsClaude && !hasClaudeKey) {
      return true;
    }
    return false;
  };

  // Render persona tooltip
  const renderTooltip = (persona) => {
    if (!showTooltip) return null;

    return (
      <div style={{
        position: 'absolute',
        background: 'rgba(0, 0, 0, 0.95)',
        color: 'white',
        padding: '12px',
        borderRadius: '8px',
        fontSize: '12px',
        zIndex: 1000,
        minWidth: '250px',
        pointerEvents: 'none',
        boxShadow: '0 4px 12px rgba(0,0,0,0.3)'
      }}>
        <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>
          {persona.name} {persona.emoji_bank[0]}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Description:</strong> {persona.description}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Tone:</strong> {persona.tone}/10 • 
          <strong> Fluff:</strong> {persona.fluff_level}/5 • 
          <strong> Filter:</strong> Level {persona.filter_level}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Style:</strong> {persona.style}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Example replies:</strong>
          <ul style={{ margin: '4px 0 0 16px', padding: 0 }}>
            {persona.example_replies?.slice(0, 2).map((reply, i) => (
              <li key={i} style={{ fontSize: '11px', fontStyle: 'italic' }}>
                "{reply}"
              </li>
            ))}
          </ul>
        </div>
        {persona.preferred_model && (
          <div style={{ fontSize: '10px', opacity: 0.8 }}>
            Model: {persona.preferred_model}
          </div>
        )}
      </div>
    );
  };

  return (
    <div style={{
      padding: '16px',
      background: '#f8f9fa',
      borderRadius: '12px',
      position: 'relative'
    }}>
      <h3 style={{ 
        fontSize: '14px', 
        fontWeight: '600',
        marginBottom: '12px',
        color: '#333'
      }}>
        🎭 Select Persona
      </h3>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(120px, 1fr))',
        gap: '8px'
      }}>
        {Object.entries(personas.personas).map(([id, persona], index) => {
          const isLocked = isPersonaLocked(index);
          const isActive = activePersona === id;
          const needsClaude = checkClaudeRequirement(persona);

          return (
            <button
              key={id}
              onClick={() => handlePersonaSelect(id, index)}
              onMouseEnter={() => setShowTooltip(id)}
              onMouseLeave={() => setShowTooltip(null)}
              style={{
                position: 'relative',
                padding: '12px 8px',
                background: isActive ? '#007bff' : (isLocked ? '#e9ecef' : 'white'),
                color: isActive ? 'white' : (isLocked ? '#6c757d' : '#333'),
                border: `2px solid ${isActive ? '#0056b3' : (isLocked ? '#dee2e6' : '#dee2e6')}`,
                borderRadius: '8px',
                cursor: isLocked ? 'not-allowed' : 'pointer',
                fontSize: '13px',
                transition: 'all 0.2s',
                opacity: isLocked ? 0.6 : 1,
                overflow: 'hidden',
                textAlign: 'center',
                transform: isActive ? 'scale(1.05)' : 'scale(1)',
                boxShadow: isActive ? '0 2px 8px rgba(0,123,255,0.3)' : 'none'
              }}
              onMouseOver={(e) => {
                if (!isLocked && !isActive) {
                  e.currentTarget.style.background = '#f0f0f0';
                  e.currentTarget.style.transform = 'scale(1.02)';
                }
              }}
              onMouseOut={(e) => {
                if (!isLocked && !isActive) {
                  e.currentTarget.style.background = 'white';
                  e.currentTarget.style.transform = 'scale(1)';
                }
              }}
              disabled={isLocked}
            >
              <div style={{ fontSize: '20px', marginBottom: '4px' }}>
                {persona.emoji_bank[0] || '🤖'}
              </div>
              <div style={{ fontWeight: isActive ? 'bold' : 'normal' }}>
                {persona.name}
              </div>
              
              {isLocked && (
                <div style={{
                  position: 'absolute',
                  top: '4px',
                  right: '4px',
                  fontSize: '16px'
                }}>
                  🔒
                </div>
              )}

              {needsClaude && !isLocked && (
                <div style={{
                  position: 'absolute',
                  bottom: '4px',
                  right: '4px',
                  background: '#ffc107',
                  color: '#000',
                  fontSize: '10px',
                  padding: '2px 4px',
                  borderRadius: '4px'
                }}>
                  ⚠️
                </div>
              )}

              {showTooltip === id && renderTooltip(persona)}
            </button>
          );
        })}
      </div>

      {/* Current persona info */}
      <div style={{
        marginTop: '16px',
        padding: '12px',
        background: 'white',
        borderRadius: '8px',
        border: '1px solid #dee2e6'
      }}>
        <div style={{ fontSize: '12px', color: '#666', marginBottom: '4px' }}>
          Active Persona
        </div>
        <div style={{ 
          fontSize: '14px', 
          fontWeight: '600',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          {personas.personas[activePersona]?.emoji_bank[0]} 
          {personas.personas[activePersona]?.name}
        </div>
        <div style={{ fontSize: '11px', color: '#666', marginTop: '4px' }}>
          {personas.personas[activePersona]?.description}
        </div>
      </div>

      {/* Upgrade modal */}
      {showUpgradeModal && (
        <div style={{
          position: 'fixed',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          background: 'rgba(0, 0, 0, 0.5)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          zIndex: 2000
        }}>
          <div style={{
            background: 'white',
            padding: '24px',
            borderRadius: '12px',
            maxWidth: '400px',
            boxShadow: '0 4px 20px rgba(0,0,0,0.3)'
          }}>
            <h3 style={{ marginBottom: '16px', color: '#333' }}>
              🔒 Premium Persona
            </h3>
            <p style={{ marginBottom: '20px', color: '#666' }}>
              This persona requires a {userTier === 'free' ? 'Pro' : 'higher tier'} subscription.
              Unlock advanced personas with enhanced capabilities!
            </p>
            <div style={{ display: 'flex', gap: '12px' }}>
              <a
                href="https://lookahcat.com/upgrade"
                target="_blank"
                rel="noopener noreferrer"
                style={{
                  flex: 1,
                  padding: '10px',
                  background: '#28a745',
                  color: 'white',
                  textAlign: 'center',
                  borderRadius: '6px',
                  textDecoration: 'none',
                  fontWeight: 'bold'
                }}
              >
                Upgrade Now
              </a>
              <button
                onClick={() => setShowUpgradeModal(false)}
                style={{
                  flex: 1,
                  padding: '10px',
                  background: '#6c757d',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  fontWeight: 'bold'
                }}
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Claude warning modal */}
      {personas.personas[activePersona] && checkClaudeRequirement(personas.personas[activePersona]) && (
        <div style={{
          marginTop: '12px',
          padding: '12px',
          background: '#fff3cd',
          border: '1px solid #ffc107',
          borderRadius: '8px',
          fontSize: '12px'
        }}>
          <strong>⚠️ Claude API Required</strong><br/>
          This persona works best with Claude. 
          <a href="#" onClick={(e) => {
            e.preventDefault();
            // Trigger plugin settings modal
            window.dispatchEvent(new CustomEvent('openPluginSettings', { detail: 'claude' }));
          }} style={{ marginLeft: '8px', color: '#007bff' }}>
            Enable Claude now →
          </a>
        </div>
      )}
    </div>
  );
}