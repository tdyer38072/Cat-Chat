import React, { useState, useEffect } from 'react';

export default function ThemeSelector({ userTier = 'lite', onThemeChange }) {
  const [themes, setThemes] = useState([]);
  const [currentTheme, setCurrentTheme] = useState('cozy_vibes');
  const [showUpgradeModal, setShowUpgradeModal] = useState(false);
  const [showTooltip, setShowTooltip] = useState(null);

  // Load themes from backend
  useEffect(() => {
    fetch('/api/themes')
      .then(res => res.json())
      .then(data => {
        setThemes(data.themes || []);
      })
      .catch(() => {
        // Fallback: load from local file
        import('../../backend/cat_chat_themes.json')
          .then(data => setThemes(data.themes || []))
          .catch(console.error);
      });
  }, []);

  // Load current theme from localStorage
  useEffect(() => {
    const stored = localStorage.getItem('ACTIVE_THEME');
    if (stored) {
      setCurrentTheme(stored);
    }
  }, []);

  // Get tier rank for comparison
  const getTierRank = (tier) => {
    const ranks = { lite: 0, pro: 1, agency: 2 };
    return ranks[tier] || 0;
  };

  // Check if theme is locked
  const isThemeLocked = (theme) => {
    const requiredTier = theme.tier_required || 'lite';
    return getTierRank(userTier) < getTierRank(requiredTier);
  };

  // Handle theme selection
  const handleThemeSelect = (theme) => {
    if (isThemeLocked(theme)) {
      setShowUpgradeModal(true);
      return;
    }

    // Apply theme
    setCurrentTheme(theme.id);
    localStorage.setItem('ACTIVE_THEME', theme.id);
    
    // Notify parent component
    if (onThemeChange) {
      onThemeChange(theme);
    }

    // Save to backend settings
    fetch('/api/settings/theme', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ active_theme: theme.id })
    }).catch(console.error);
  };

  // Surprise Me button - random unlocked theme
  const handleSurpriseMe = () => {
    const unlockedThemes = themes.filter(theme => !isThemeLocked(theme));
    const availableThemes = unlockedThemes.filter(theme => theme.id !== currentTheme);
    
    if (availableThemes.length > 0) {
      const randomTheme = availableThemes[Math.floor(Math.random() * availableThemes.length)];
      handleThemeSelect(randomTheme);
    }
  };

  // Render theme tooltip
  const renderTooltip = (theme) => {
    if (showTooltip !== theme.id) return null;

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
        boxShadow: '0 4px 12px rgba(0,0,0,0.3)',
        top: '100%',
        left: '50%',
        transform: 'translateX(-50%)',
        marginTop: '8px'
      }}>
        <div style={{ fontWeight: 'bold', marginBottom: '8px' }}>
          {theme.name}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Description:</strong> {theme.description}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Default Persona:</strong> {theme.default_persona}
        </div>
        <div style={{ marginBottom: '6px' }}>
          <strong>Tier Required:</strong> {theme.tier_required || 'lite'}
        </div>
        {theme.effects && Object.keys(theme.effects).length > 0 && (
          <div style={{ fontSize: '10px', opacity: 0.8 }}>
            <strong>Effects:</strong> {Object.keys(theme.effects).join(', ')}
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
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: '12px'
      }}>
        <h3 style={{ 
          fontSize: '14px', 
          fontWeight: '600',
          color: '#333',
          margin: 0
        }}>
          🎨 Theme Selector
        </h3>
        
        <button
          onClick={handleSurpriseMe}
          style={{
            padding: '6px 12px',
            background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            fontSize: '12px',
            fontWeight: 'bold',
            cursor: 'pointer',
            transition: 'transform 0.2s'
          }}
          onMouseOver={(e) => e.target.style.transform = 'scale(1.05)'}
          onMouseOut={(e) => e.target.style.transform = 'scale(1)'}
        >
          🎁 Surprise Me
        </button>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(140px, 1fr))',
        gap: '10px',
        maxHeight: '300px',
        overflowY: 'auto'
      }}>
        {themes.map((theme) => {
          const isLocked = isThemeLocked(theme);
          const isActive = currentTheme === theme.id;

          return (
            <div
              key={theme.id}
              style={{ position: 'relative' }}
              onMouseEnter={() => setShowTooltip(theme.id)}
              onMouseLeave={() => setShowTooltip(null)}
            >
              <button
                onClick={() => handleThemeSelect(theme)}
                style={{
                  width: '100%',
                  padding: '12px 8px',
                  background: isActive ? 
                    'linear-gradient(135deg, #28a745 0%, #20c997 100%)' : 
                    (isLocked ? '#e9ecef' : 'white'),
                  color: isActive ? 'white' : (isLocked ? '#6c757d' : '#333'),
                  border: `2px solid ${isActive ? '#20c997' : (isLocked ? '#dee2e6' : '#dee2e6')}`,
                  borderRadius: '8px',
                  cursor: isLocked ? 'not-allowed' : 'pointer',
                  fontSize: '12px',
                  transition: 'all 0.2s',
                  opacity: isLocked ? 0.6 : 1,
                  textAlign: 'center',
                  transform: isActive ? 'scale(1.05)' : 'scale(1)',
                  boxShadow: isActive ? '0 2px 8px rgba(40,167,69,0.3)' : 'none',
                  position: 'relative'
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
                <div style={{ 
                  fontWeight: isActive ? 'bold' : 'normal',
                  marginBottom: '4px'
                }}>
                  {theme.name}
                </div>
                
                {theme.effects && Object.keys(theme.effects).length > 0 && (
                  <div style={{
                    fontSize: '10px',
                    opacity: 0.7,
                    color: isActive ? 'rgba(255,255,255,0.8)' : '#666'
                  }}>
                    ✨ Effects
                  </div>
                )}
                
                {isLocked && (
                  <div style={{
                    position: 'absolute',
                    top: '6px',
                    right: '6px',
                    fontSize: '14px'
                  }}>
                    🔒
                  </div>
                )}
              </button>
              
              {renderTooltip(theme)}
            </div>
          );
        })}
      </div>

      {/* Current theme info */}
      <div style={{
        marginTop: '16px',
        padding: '12px',
        background: 'white',
        borderRadius: '8px',
        border: '1px solid #dee2e6'
      }}>
        <div style={{ fontSize: '12px', color: '#666', marginBottom: '4px' }}>
          Active Theme
        </div>
        <div style={{ 
          fontSize: '14px', 
          fontWeight: '600',
          display: 'flex',
          alignItems: 'center',
          gap: '8px'
        }}>
          🎨 {themes.find(t => t.id === currentTheme)?.name || 'Default Theme'}
        </div>
        <div style={{ fontSize: '11px', color: '#666', marginTop: '4px' }}>
          {themes.find(t => t.id === currentTheme)?.description || 'Loading...'}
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
              🔒 Premium Theme
            </h3>
            <p style={{ marginBottom: '20px', color: '#666' }}>
              This theme requires a {userTier === 'lite' ? 'Pro' : 'higher tier'} subscription.
              Unlock stunning visual themes with animated effects!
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
    </div>
  );
}