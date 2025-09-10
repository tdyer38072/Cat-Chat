// [CLAUDE ENHANCEMENT] - Centralized configuration with environment variable support

// Backend API configuration
export const API_BASE_URL = import.meta.env.CATCHAT_API_URL || 'http://localhost:5000';
export const API_TIMEOUT = 30000; // 30 seconds

// [CLAUDE ENHANCEMENT] - Fixed API endpoints to match backend routes
export const API_ENDPOINTS = {
  // Health & Status
  health: '/api/health',
  status: '/api/status',
  
  // Chat & Messages
  chat: '/api/chat',
  upload: '/api/upload',
  
  // Memory Management
  memory: {
    entries: '/api/memory/entries',
    search: '/api/memory/search',
    contexts: '/api/memory/contexts',
    settings: '/api/memory/settings',
    save: '/api/memory/save',
    stats: '/api/memory/stats'
  },
  
  // Plugin Management
  plugins: {
    list: '/api/plugins',
    load: (name) => `/api/plugins/${name}/load`,
    unload: (name) => `/api/plugins/${name}/unload`,
    reload: (name) => `/api/plugins/${name}/reload`,
    call: (name) => `/api/plugins/${name}/call`,
    enable: (name) => `/api/plugins/${name}/enable`,
    disable: (name) => `/api/plugins/${name}/disable`,
    config: (name) => `/api/plugins/${name}/config`
  },
  
  // Agent Routes
  agent: {
    status: '/api/agent',
    start: '/api/agent/start',
    stop: '/api/agent/stop'
  },
  
  // [CLAUDE ENHANCEMENT] - CampfireBot Community Integration
  campfire: {
    scan: '/api/campfire/scan',
    feed: '/api/campfire/feed',
    trending: '/api/campfire/trending',
    search: '/api/campfire/search',
    create: '/api/campfire/create',
    reply: '/api/campfire/reply',
    embedded: '/api/campfire/embedded',
    notifications: '/api/campfire/notifications',
    schedule: '/api/campfire/schedule'
  }
};

// Authentication
export const ACCESS_TOKEN = import.meta.env.CATCHAT_ACCESS_TOKEN || 'CATCHATPRO2025';

// Feature flags
export const FEATURES = {
  USE_MEMORY: true,
  USE_VECTOR_SEARCH: true,
  ENABLE_VOICE: true,
  ENABLE_FIRELANE: true,
  ENABLE_PLUGINS: true,
  DEBUG_MODE: import.meta.env.DEV || false
};

// UI Configuration
export const UI_CONFIG = {
  MAX_MESSAGE_LENGTH: 4000,
  MAX_UPLOAD_SIZE: 50 * 1024 * 1024, // 50MB
  AUTOSAVE_INTERVAL: 30000, // 30 seconds
  THEME: 'light' // 'light' or 'dark'
};

// Plugin configurations
export const PLUGIN_CONFIG = {
  openai: {
    name: 'OpenAI',
    icon: '🤖',
    requiresKey: true,
    keyName: 'OPENAI_API_KEY',
    models: ['gpt-4', 'gpt-3.5-turbo']
  },
  claude: {
    name: 'Claude',
    icon: '🎭',
    requiresKey: true,
    keyName: 'CLAUDE_API_KEY',
    models: ['claude-3-opus', 'claude-3-sonnet']
  },
  whisper: {
    name: 'Whisper',
    icon: '🎤',
    requiresKey: true,
    keyName: 'OPENAI_API_KEY',
    models: ['whisper-1']
  },
  elevenlabs: {
    name: 'ElevenLabs',
    icon: '🔊',
    requiresKey: true,
    keyName: 'ELEVENLABS_API_KEY'
  },
  drive: {
    name: 'Google Drive',
    icon: '📁',
    requiresKey: true,
    keyName: 'GOOGLE_DRIVE_TOKEN'
  },
  notion: {
    name: 'Notion',
    icon: '📝',
    requiresKey: true,
    keyName: 'NOTION_TOKEN'
  }
};

// [CLAUDE ENHANCEMENT] - Helper function to build API URLs
export const buildApiUrl = (endpoint) => {
  return `${API_BASE_URL}${endpoint}`;
};

// [CLAUDE ENHANCEMENT] - Helper function for API headers
export const getApiHeaders = (additionalHeaders = {}) => {
  return {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${ACCESS_TOKEN}`,
    ...additionalHeaders
  };
};

// [CLAUDE ENHANCEMENT] - API request helper
export const apiRequest = async (endpoint, options = {}) => {
  const url = buildApiUrl(endpoint);
  const headers = getApiHeaders(options.headers);
  
  try {
    const response = await fetch(url, {
      ...options,
      headers,
      signal: AbortSignal.timeout(API_TIMEOUT)
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.status} ${response.statusText}`);
    }
    
    return await response.json();
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('Request timeout');
    }
    throw error;
  }
};

export default {
  API_BASE_URL,
  API_ENDPOINTS,
  ACCESS_TOKEN,
  FEATURES,
  UI_CONFIG,
  PLUGIN_CONFIG,
  buildApiUrl,
  getApiHeaders,
  apiRequest
};
