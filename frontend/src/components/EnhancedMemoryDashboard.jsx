import React, { useState, useEffect } from 'react';
import { api } from '../api/client.jsx';

const EnhancedMemoryDashboard = () => {
  const [themes, setThemes] = useState([]);
  const [personas, setPersonas] = useState([]);
  const [memoryStats, setMemoryStats] = useState({});
  const [memoryAnalytics, setMemoryAnalytics] = useState({});
  const [currentTheme, setCurrentTheme] = useState('default');
  const [currentPersona, setCurrentPersona] = useState('default');
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    setLoading(true);
    try {
      const [themesData, personasData, healthData, analyticsData] = await Promise.all([
        api.getThemes().catch(() => ({ themes: [] })),
        api.getPersonas().catch(() => ({ personas: [] })),
        api.getEnhancedHealth().catch(() => ({ components: {} })),
        api.getMemoryAnalytics().catch(() => ({ analytics: {} }))
      ]);
      
      setThemes(themesData.themes || []);
      setPersonas(personasData.personas || []);
      setMemoryStats(healthData.components || {});
      setMemoryAnalytics(analyticsData.analytics || {});
    } catch (error) {
      console.error('Failed to load dashboard data:', error);
    }
    setLoading(false);
  };

  const handleThemeChange = async (themeId) => {
    setCurrentTheme(themeId);
    // TODO: Save theme preference to backend
  };

  const handlePersonaChange = async (personaId) => {
    setCurrentPersona(personaId);
    // TODO: Save persona preference to backend
  };

  const handleMemorySearch = async () => {
    if (!searchQuery.trim()) return;
    
    try {
      const results = await api.searchMemory(searchQuery);
      setSearchResults(results.results || []);
    } catch (error) {
      console.error('Memory search failed:', error);
    }
  };

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', padding: '2rem' }}>
        <div>Loading enhanced memory system...</div>
      </div>
    );
  }

  return (
    <div style={{ 
      display: 'grid', 
      gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', 
      gap: '1.5rem',
      padding: '0.5rem'
    }}>
      
      {/* Theme Selector Section */}
      <div style={{
        background: 'white',
        borderRadius: '12px',
        padding: '1.5rem',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
      }}>
        <h3 style={{ margin: '0 0 1rem 0', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          🎨 Themes <span style={{ fontSize: '0.8rem', opacity: 0.6 }}>({themes.length} available)</span>
        </h3>
        
        <div style={{ 
          display: 'grid', 
          gridTemplateColumns: 'repeat(auto-fill, minmax(80px, 1fr))',
          gap: '0.5rem',
          maxHeight: '200px',
          overflowY: 'auto'
        }}>
          {themes.slice(0, 12).map(theme => (
            <button 
              key={theme.id}
              onClick={() => handleThemeChange(theme.id)}
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                padding: '0.5rem',
                border: currentTheme === theme.id ? '2px solid #3b82f6' : '1px solid #e5e7eb',
                borderRadius: '8px',
                background: currentTheme === theme.id ? '#eff6ff' : 'white',
                cursor: 'pointer',
                fontSize: '0.75rem',
                transition: 'all 0.2s'
              }}
            >
              <div style={{
                width: '30px',
                height: '30px',
                borderRadius: '50%',
                background: theme.primary_color || '#667eea',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                marginBottom: '0.25rem',
                fontSize: '1rem'
              }}>
                {theme.icon || '🎨'}
              </div>
              <span>{theme.name}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Persona Selector Section */}
      <div style={{
        background: 'white',
        borderRadius: '12px',
        padding: '1.5rem',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
      }}>
        <h3 style={{ margin: '0 0 1rem 0', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          🎭 AI Personalities <span style={{ fontSize: '0.8rem', opacity: 0.6 }}>({personas.length} available)</span>
        </h3>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', maxHeight: '200px', overflowY: 'auto' }}>
          {personas.map(persona => (
            <button
              key={persona.id}
              onClick={() => handlePersonaChange(persona.id)}
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '0.75rem',
                padding: '0.75rem',
                border: currentPersona === persona.id ? '2px solid #3b82f6' : '1px solid #e5e7eb',
                borderRadius: '8px',
                background: currentPersona === persona.id ? '#eff6ff' : 'white',
                cursor: 'pointer',
                textAlign: 'left',
                transition: 'all 0.2s'
              }}
            >
              <div style={{ fontSize: '1.5rem' }}>{persona.avatar || '🤖'}</div>
              <div style={{ flex: 1 }}>
                <h4 style={{ margin: '0', fontSize: '0.9rem', fontWeight: '600' }}>{persona.name}</h4>
                <p style={{ margin: '0.25rem 0 0 0', fontSize: '0.75rem', opacity: 0.7 }}>{persona.description}</p>
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Memory System Status */}
      <div style={{
        background: 'white',
        borderRadius: '12px',
        padding: '1.5rem',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
      }}>
        <h3 style={{ margin: '0 0 1rem 0', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          🧠 Memory System Status
        </h3>
        
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '0.9rem' }}>Enhanced Memory:</span>
            <span style={{ 
              fontSize: '0.8rem', 
              padding: '0.25rem 0.5rem', 
              borderRadius: '4px',
              background: memoryStats.enhanced_memory ? '#dcfce7' : '#fee2e2',
              color: memoryStats.enhanced_memory ? '#166534' : '#dc2626'
            }}>
              {memoryStats.enhanced_memory ? '✅ Active' : '❌ Inactive'}
            </span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '0.9rem' }}>Vector Search:</span>
            <span style={{ 
              fontSize: '0.8rem',
              padding: '0.25rem 0.5rem', 
              borderRadius: '4px',
              background: memoryStats.vector_memory ? '#dcfce7' : '#fee2e2',
              color: memoryStats.vector_memory ? '#166534' : '#dc2626'
            }}>
              {memoryStats.vector_memory ? '✅ Ready' : '❌ Offline'}
            </span>
          </div>
          
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <span style={{ fontSize: '0.9rem' }}>Auto Backup:</span>
            <span style={{ 
              fontSize: '0.8rem',
              padding: '0.25rem 0.5rem', 
              borderRadius: '4px',
              background: memoryStats.backup_handler ? '#dcfce7' : '#fee2e2',
              color: memoryStats.backup_handler ? '#166534' : '#dc2626'
            }}>
              {memoryStats.backup_handler ? '✅ Protected' : '❌ No Backup'}
            </span>
          </div>
        </div>
        
        {/* Memory Analytics */}
        {memoryAnalytics.total_entries && (
          <div style={{ marginTop: '1rem', padding: '0.75rem', background: '#f8fafc', borderRadius: '6px' }}>
            <div style={{ fontSize: '0.8rem', opacity: 0.7, marginBottom: '0.5rem' }}>Quick Stats:</div>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '0.5rem', fontSize: '0.75rem' }}>
              <span>Total Memories: {memoryAnalytics.total_entries}</span>
              <span>This Week: {memoryAnalytics.week_entries || 0}</span>
              <span>Search Queries: {memoryAnalytics.search_count || 0}</span>
              <span>Success Rate: {memoryAnalytics.success_rate || 0}%</span>
            </div>
          </div>
        )}
      </div>

      {/* Memory Search Section */}
      <div style={{
        background: 'white',
        borderRadius: '12px',
        padding: '1.5rem',
        boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
        gridColumn: '1 / -1'  // Full width
      }}>
        <h3 style={{ margin: '0 0 1rem 0', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          🔍 Memory Search
        </h3>
        
        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Search your conversation history..."
            style={{
              flex: 1,
              padding: '0.5rem',
              border: '1px solid #e5e7eb',
              borderRadius: '6px',
              fontSize: '0.9rem'
            }}
            onKeyPress={(e) => e.key === 'Enter' && handleMemorySearch()}
          />
          <button
            onClick={handleMemorySearch}
            style={{
              padding: '0.5rem 1rem',
              background: '#3b82f6',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontSize: '0.9rem'
            }}
          >
            Search
          </button>
        </div>
        
        {searchResults.length > 0 && (
          <div style={{ maxHeight: '200px', overflowY: 'auto' }}>
            <div style={{ fontSize: '0.8rem', opacity: 0.7, marginBottom: '0.5rem' }}>
              Found {searchResults.length} memories:
            </div>
            {searchResults.map((result, index) => (
              <div key={index} style={{
                padding: '0.75rem',
                border: '1px solid #e5e7eb',
                borderRadius: '6px',
                marginBottom: '0.5rem',
                fontSize: '0.85rem'
              }}>
                <div style={{ fontWeight: '600', marginBottom: '0.25rem' }}>{result.content}</div>
                <div style={{ fontSize: '0.75rem', opacity: 0.6 }}>{result.timestamp}</div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default EnhancedMemoryDashboard;