// [CLAUDE ENHANCEMENT] - Complete login screen with API key management
import React, { useState } from 'react';
import { PLUGIN_CONFIG } from '../config.js';

export default function LoginScreen({ onLogin }) {
  const [activeTab, setActiveTab] = useState('openai');
  const [apiKeys, setApiKeys] = useState({
    openai: localStorage.getItem('OPENAI_API_KEY') || '',
    claude: localStorage.getItem('CLAUDE_API_KEY') || ''
  });
  const [showKeys, setShowKeys] = useState({
    openai: false,
    claude: false
  });
  const [error, setError] = useState('');

  // [CLAUDE ENHANCEMENT] - Handle API key input
  const handleKeyChange = (provider, value) => {
    setApiKeys(prev => ({ ...prev, [provider]: value }));
    setError('');
  };

  // [CLAUDE ENHANCEMENT] - Save API keys and login
  const handleSave = () => {
    if (!apiKeys[activeTab]) {
      setError(`Please enter your ${PLUGIN_CONFIG[activeTab].name} API key`);
      return;
    }

    // Save to localStorage
    if (apiKeys.openai) {
      localStorage.setItem('OPENAI_API_KEY', apiKeys.openai);
    }
    if (apiKeys.claude) {
      localStorage.setItem('CLAUDE_API_KEY', apiKeys.claude);
    }

    // Set default agent
    localStorage.setItem('activeAgent', activeTab);

    // Trigger login
    onLogin();
  };

  // [CLAUDE ENHANCEMENT] - Skip setup if user wants to use without API
  const handleSkip = () => {
    localStorage.setItem('activeAgent', 'offline');
    onLogin();
  };

  return (
    <div style={{
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      minHeight: '100vh',
      background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
      padding: '2rem'
    }}>
      <div style={{
        background: 'white',
        borderRadius: '1rem',
        padding: '2rem',
        maxWidth: '28rem',
        width: '100%',
        boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)'
      }}>
        {/* Logo and Title */}
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <h1 style={{
            fontSize: '2rem',
            fontWeight: 'bold',
            color: '#2563eb',
            marginBottom: '0.5rem'
          }}>
            CAT CHAT
          </h1>
          <p style={{ color: '#6b7280', fontSize: '0.875rem' }}>
            Multi-agent AI Platform v1.11
          </p>
        </div>

        {/* Tab Selector */}
        <div style={{
          display: 'flex',
          gap: '0.5rem',
          marginBottom: '1.5rem',
          padding: '0.25rem',
          background: '#f3f4f6',
          borderRadius: '0.5rem'
        }}>
          {['openai', 'claude'].map(provider => (
            <button
              key={provider}
              onClick={() => setActiveTab(provider)}
              style={{
                flex: 1,
                padding: '0.5rem',
                background: activeTab === provider ? 'white' : 'transparent',
                border: 'none',
                borderRadius: '0.375rem',
                fontSize: '0.875rem',
                fontWeight: activeTab === provider ? '600' : '400',
                color: activeTab === provider ? '#111827' : '#6b7280',
                cursor: 'pointer',
                transition: 'all 0.2s',
                boxShadow: activeTab === provider ? '0 1px 2px 0 rgba(0, 0, 0, 0.05)' : 'none'
              }}
            >
              {PLUGIN_CONFIG[provider].icon} {PLUGIN_CONFIG[provider].name}
            </button>
          ))}
        </div>

        {/* API Key Input */}
        <div style={{ marginBottom: '1.5rem' }}>
          <label style={{
            display: 'block',
            fontSize: '0.875rem',
            fontWeight: '500',
            color: '#374151',
            marginBottom: '0.5rem'
          }}>
            {PLUGIN_CONFIG[activeTab].name} API Key
          </label>
          <div style={{ position: 'relative' }}>
            <input
              type={showKeys[activeTab] ? 'text' : 'password'}
              value={apiKeys[activeTab]}
              onChange={(e) => handleKeyChange(activeTab, e.target.value)}
              placeholder={`Enter your ${PLUGIN_CONFIG[activeTab].name} API key`}
              style={{
                width: '100%',
                padding: '0.625rem 3rem 0.625rem 0.875rem',
                border: '1px solid #d1d5db',
                borderRadius: '0.5rem',
                fontSize: '0.875rem',
                outline: 'none',
                transition: 'all 0.2s'
              }}
              onFocus={(e) => {
                e.target.style.borderColor = '#2563eb';
                e.target.style.boxShadow = '0 0 0 3px rgba(37, 99, 235, 0.1)';
              }}
              onBlur={(e) => {
                e.target.style.borderColor = '#d1d5db';
                e.target.style.boxShadow = 'none';
              }}
            />
            <button
              onClick={() => setShowKeys(prev => ({ ...prev, [activeTab]: !prev[activeTab] }))}
              style={{
                position: 'absolute',
                right: '0.75rem',
                top: '50%',
                transform: 'translateY(-50%)',
                background: 'transparent',
                border: 'none',
                color: '#6b7280',
                cursor: 'pointer',
                fontSize: '1.25rem'
              }}
            >
              {showKeys[activeTab] ? '👁️' : '👁️‍🗨️'}
            </button>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div style={{
            padding: '0.75rem',
            background: '#fee2e2',
            color: '#991b1b',
            borderRadius: '0.5rem',
            fontSize: '0.875rem',
            marginBottom: '1rem'
          }}>
            {error}
          </div>
        )}

        {/* Help Links */}
        <div style={{
          marginBottom: '1.5rem',
          padding: '0.75rem',
          background: '#f3f4f6',
          borderRadius: '0.5rem',
          fontSize: '0.875rem'
        }}>
          <p style={{ color: '#4b5563', marginBottom: '0.5rem' }}>
            Need an API key?
          </p>
          <div style={{ display: 'flex', gap: '1rem' }}>
            <a
              href="https://platform.openai.com/api-keys"
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: '#2563eb' }}
            >
              Get OpenAI Key →
            </a>
            <a
              href="https://console.anthropic.com/settings/keys"
              target="_blank"
              rel="noopener noreferrer"
              style={{ color: '#2563eb' }}
            >
              Get Claude Key →
            </a>
          </div>
        </div>

        {/* Action Buttons */}
        <div style={{ display: 'flex', gap: '0.75rem' }}>
          <button
            onClick={handleSave}
            style={{
              flex: 1,
              padding: '0.625rem',
              background: '#2563eb',
              color: 'white',
              border: 'none',
              borderRadius: '0.5rem',
              fontSize: '0.875rem',
              fontWeight: '500',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
            onMouseEnter={(e) => {
              e.target.style.background = '#1d4ed8';
            }}
            onMouseLeave={(e) => {
              e.target.style.background = '#2563eb';
            }}
          >
            Continue
          </button>
          <button
            onClick={handleSkip}
            style={{
              padding: '0.625rem 1.5rem',
              background: 'transparent',
              color: '#6b7280',
              border: '1px solid #e5e7eb',
              borderRadius: '0.5rem',
              fontSize: '0.875rem',
              fontWeight: '500',
              cursor: 'pointer',
              transition: 'all 0.2s'
            }}
            onMouseEnter={(e) => {
              e.target.style.background = '#f9fafb';
            }}
            onMouseLeave={(e) => {
              e.target.style.background = 'transparent';
            }}
          >
            Skip
          </button>
        </div>

        {/* [CLAUDE ENHANCEMENT] - Privacy notice */}
        <p style={{
          marginTop: '1.5rem',
          fontSize: '0.75rem',
          color: '#9ca3af',
          textAlign: 'center'
        }}>
          Your API keys are stored locally in your browser and never sent to our servers.
        </p>
      </div>
    </div>
  );
}