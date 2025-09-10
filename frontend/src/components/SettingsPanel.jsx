import React, { useState, useEffect } from 'react';
import AdminDashboard from './AdminDashboard';
import { useI18n, LanguageSelector } from '../hooks/useI18n.jsx';

// ----------------------
// SETTINGS PANEL (Cat Fluff + Cat Psychic + Admin)
// ----------------------
export default function SettingsPanel() {
  const { t } = useI18n();
  const [catFluff, setCatFluff] = useState(1);
  const [catPsychic, setCatPsychic] = useState(1);
  const [showAdmin, setShowAdmin] = useState(false);
  const [isAdminUser, setIsAdminUser] = useState(false);

  useEffect(() => {
    async function loadSettings() {
      try {
        const res = await fetch('/backend/infra/instruction_memory.json');
        const data = await res.json();
        if (data.cat_fluff_level !== undefined) setCatFluff(data.cat_fluff_level);
        if (data.cat_psychic_level !== undefined) setCatPsychic(data.cat_psychic_level);
      } catch {}
    }
    
    // Check if user has admin access
    async function checkAdminAccess() {
      try {
        const token = localStorage.getItem('admin_token');
        if (token) {
          const res = await fetch('/api/admin/usage', {
            headers: { 'Authorization': `Bearer ${token}` }
          });
          if (res.ok) {
            setIsAdminUser(true);
          }
        }
      } catch {}
    }
    
    loadSettings();
    checkAdminAccess();
  }, []);

  const saveSettings = async () => {
    try {
      await fetch('/api/save_instructions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          cat_fluff_level: catFluff,
          cat_psychic_level: catPsychic
        })
      });
      alert(`✅ ${t('settings.saved_local')}`);
    } catch (e) {
      alert(`❌ ${t('errors.general')}`);
    }
  };

  return (
    <div className="p-6 bg-white rounded-xl shadow-md">
      <h2 className="text-xl font-bold mb-4">⚙️ {t('settings.title')}</h2>

      {!showAdmin ? (
        <>
          {/* [CLAUDE ENHANCEMENT] - Language Settings Section */}
          <div className="mb-6 p-4 bg-gray-50 rounded-lg">
            <h3 className="font-semibold mb-3">🌍 {t('settings.language')}</h3>
            <LanguageSelector style={{ width: '100%' }} />
          </div>

          <div className="mb-4">
            <label className="font-semibold">🐱✨ Cat Fluff Level: {catFluff}</label>
            <input
              type="range"
              min="0"
              max="3"
              value={catFluff}
              onChange={e => setCatFluff(parseInt(e.target.value))}
              className="w-full"
            />
          </div>

          <div className="mb-4">
            <label className="font-semibold">🔮 Cat Psychic Level: {catPsychic}</label>
            <input
              type="range"
              min="0"
              max="4"
              value={catPsychic}
              onChange={e => setCatPsychic(parseInt(e.target.value))}
              className="w-full"
            />
          </div>

          <div className="flex space-x-2">
            <button
              onClick={saveSettings}
              className="px-4 py-2 bg-blue-500 text-white rounded"
            >
              {t('actions.save')}
            </button>
            
            {isAdminUser && (
              <button
                onClick={() => setShowAdmin(true)}
                className="px-4 py-2 bg-purple-600 text-white rounded"
              >
                🔧 Admin Dashboard
              </button>
            )}
          </div>
        </>
      ) : (
        <>
          <button
            onClick={() => setShowAdmin(false)}
            className="mb-4 px-4 py-2 bg-gray-500 text-white rounded"
          >
            ← Back to Settings
          </button>
          <AdminDashboard />
        </>
      )}
    </div>
  );
}
