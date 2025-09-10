// [CLAUDE ENHANCEMENT] - Centralized API client with error handling and retries
import { API_BASE_URL, ACCESS_TOKEN, API_TIMEOUT } from '../config.js';

class APIClient {
  constructor() {
    this.baseURL = API_BASE_URL;
    this.token = ACCESS_TOKEN;
    this.timeout = API_TIMEOUT;
    this.retryAttempts = 3;
    this.retryDelay = 1000; // 1 second
  }

  // [CLAUDE ENHANCEMENT] - Build headers with auth
  getHeaders(customHeaders = {}) {
    return {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${this.token}`,
      ...customHeaders
    };
  }

  // [CLAUDE ENHANCEMENT] - Sleep helper for retries
  sleep(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
  }

  // [CLAUDE ENHANCEMENT] - Main request method with retries
  async request(endpoint, options = {}, retries = this.retryAttempts) {
    const url = `${this.baseURL}${endpoint}`;
    const config = {
      ...options,
      headers: this.getHeaders(options.headers),
      signal: AbortSignal.timeout(this.timeout)
    };

    try {
      const response = await fetch(url, config);
      
      // [CLAUDE ENHANCEMENT] - Handle different response types
      if (!response.ok) {
        // Handle specific error codes
        if (response.status === 401) {
          throw new Error('Unauthorized: Please check your API credentials');
        }
        if (response.status === 404) {
          throw new Error(`Endpoint not found: ${endpoint}`);
        }
        if (response.status === 500) {
          throw new Error('Server error: Backend may be down');
        }
        
        // Try to get error message from response
        let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
        try {
          const errorData = await response.json();
          errorMessage = errorData.error || errorData.message || errorMessage;
        } catch {
          // If can't parse JSON, use default message
        }
        
        throw new Error(errorMessage);
      }

      // [CLAUDE ENHANCEMENT] - Parse response based on content type
      const contentType = response.headers.get('content-type');
      if (contentType && contentType.includes('application/json')) {
        return await response.json();
      } else {
        return await response.text();
      }
      
    } catch (error) {
      // [CLAUDE ENHANCEMENT] - Handle timeout
      if (error.name === 'AbortError') {
        throw new Error('Request timeout - server took too long to respond');
      }
      
      // [CLAUDE ENHANCEMENT] - Retry on network errors
      if (retries > 0 && !error.message.includes('Unauthorized')) {
        console.log(`Retrying request to ${endpoint} (${retries} attempts left)`);
        await this.sleep(this.retryDelay);
        return this.request(endpoint, options, retries - 1);
      }
      
      throw error;
    }
  }

  // [CLAUDE ENHANCEMENT] - Convenience methods
  async get(endpoint, params = {}) {
    // Build query string from params
    const queryString = new URLSearchParams(params).toString();
    const fullEndpoint = queryString ? `${endpoint}?${queryString}` : endpoint;
    
    return this.request(fullEndpoint, {
      method: 'GET'
    });
  }

  async post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data)
    });
  }

  async put(endpoint, data) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data)
    });
  }

  async delete(endpoint) {
    return this.request(endpoint, {
      method: 'DELETE'
    });
  }

  async patch(endpoint, data) {
    return this.request(endpoint, {
      method: 'PATCH',
      body: JSON.stringify(data)
    });
  }

  // [CLAUDE ENHANCEMENT] - File upload method
  async upload(endpoint, file, additionalData = {}) {
    const formData = new FormData();
    formData.append('file', file);
    
    // Add any additional data
    Object.keys(additionalData).forEach(key => {
      formData.append(key, additionalData[key]);
    });
    
    return this.request(endpoint, {
      method: 'POST',
      body: formData,
      headers: {
        // Don't set Content-Type - browser will set it with boundary
        'Authorization': `Bearer ${this.token}`
      }
    });
  }

  // [CLAUDE ENHANCEMENT] - Health check
  async healthCheck() {
    try {
      const response = await this.get('/api/health');
      return {
        status: 'connected',
        data: response
      };
    } catch (error) {
      return {
        status: 'offline',
        error: error.message
      };
    }
  }

  // [CLAUDE ENHANCEMENT] - Batch requests
  async batch(requests) {
    const promises = requests.map(req => {
      const { method, endpoint, data } = req;
      
      switch (method.toLowerCase()) {
        case 'get':
          return this.get(endpoint);
        case 'post':
          return this.post(endpoint, data);
        case 'put':
          return this.put(endpoint, data);
        case 'delete':
          return this.delete(endpoint);
        default:
          return Promise.reject(new Error(`Unknown method: ${method}`));
      }
    });
    
    return Promise.allSettled(promises);
  }

  // [CLAUDE ENHANCEMENT] - WebSocket connection helper
  createWebSocket(path) {
    const wsURL = this.baseURL.replace(/^http/, 'ws') + path;
    const ws = new WebSocket(wsURL);
    
    // Add auth on connection
    ws.addEventListener('open', () => {
      ws.send(JSON.stringify({
        type: 'auth',
        token: this.token
      }));
    });
    
    return ws;
  }
}

// [CLAUDE ENHANCEMENT] - Export singleton instance
const apiClient = new APIClient();

// [CLAUDE ENHANCEMENT] - Named exports for specific API calls
export const api = {
  // Chat - ENHANCED MEMORY INTEGRATED
  sendMessage: async (message, context = {}) => {
    const response = await apiClient.post('/api/chat', { 
      message: message,
      persona_id: context.persona_id || 'default',
      user_id: context.user_id || 'default',
      context: {
        agent: context.agent || 'claude',
        enhanced_memory: true
      }
    });
    
    return {
      ...response,
      source: response.source || 'enhanced_memory'
    };
  },
  
  // Enhanced Memory API calls
  getThemes: () => 
    apiClient.get('/api/themes'),
  getPersonas: () => 
    apiClient.get('/api/personas'),
  getEnhancedHealth: () => 
    apiClient.get('/api/enhanced/health'),
  getMemoryAnalytics: () => 
    apiClient.get('/api/memory/analytics'),
  
  // Memory
  getMemoryEntries: (params) => 
    apiClient.get('/api/memory/entries', params),
  addMemoryEntry: (entry) => 
    apiClient.post('/api/memory/entries', entry),
  searchMemory: (query) => 
    apiClient.post('/api/memory/search', { query }),
  
  // Plugins
  getPlugins: () => 
    apiClient.get('/api/plugins'),
  enablePlugin: (name) => 
    apiClient.post(`/api/plugins/${name}/enable`),
  disablePlugin: (name) => 
    apiClient.post(`/api/plugins/${name}/disable`),
  callPlugin: (name, method, data) => 
    apiClient.post(`/api/plugins/${name}/call`, { method, ...data }),
  
  // Files
  uploadFile: (file) => 
    apiClient.upload('/api/upload', file),
  
  // System
  getHealth: () => 
    apiClient.healthCheck(),
  getStatus: () => 
    apiClient.get('/api/status')
};

export default apiClient;