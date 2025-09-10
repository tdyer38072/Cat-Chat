import axios, { AxiosInstance, AxiosResponse } from 'axios';
import NetInfo from '@react-native-netinfo/netinfo';
import AsyncStorage from '@react-native-async-storage/async-storage';

export interface ApiConfig {
  baseURL: string;
  timeout: number;
  retryAttempts: number;
}

export interface ChatMessage {
  message: string;
  persona_id?: string;
  user_id?: string;
  compress_response?: boolean;
  minimal_response?: boolean;
}

export interface ChatResponse {
  success: boolean;
  response: string;
  persona_id: string;
  conversation_id?: string;
  timestamp: string;
  compressed?: boolean;
  data?: any;
}

export interface SyncRequest {
  user_id: string;
  last_sync_timestamp?: string;
  conversations: Array<{
    user_message: string;
    ai_response: string;
    persona_id: string;
    timestamp: string;
  }>;
}

export interface VoiceConversationRequest {
  audio: File;
  session_id?: string;
  persona_id?: string;
  user_id?: string;
  compress_audio?: boolean;
}

export class ApiService {
  private client: AxiosInstance;
  private config: ApiConfig;
  private isOnline: boolean = true;

  constructor(config?: Partial<ApiConfig>) {
    this.config = {
      baseURL: 'http://localhost:5000', // Default CAT CHAT server
      timeout: 15000, // 15 second timeout for mobile
      retryAttempts: 3,
      ...config,
    };

    this.client = axios.create({
      baseURL: this.config.baseURL,
      timeout: this.config.timeout,
      headers: {
        'Content-Type': 'application/json',
        'User-Agent': 'CatChatMobile/1.0',
      },
    });

    this.setupInterceptors();
    this.monitorNetworkStatus();
  }

  private setupInterceptors() {
    // Request interceptor for debugging and auth
    this.client.interceptors.request.use(
      (config) => {
        console.log(`📡 API Request: ${config.method?.toUpperCase()} ${config.url}`);
        return config;
      },
      (error) => {
        console.error('❌ API Request Error:', error);
        return Promise.reject(error);
      }
    );

    // Response interceptor for error handling and decompression
    this.client.interceptors.response.use(
      (response) => {
        console.log(`✅ API Response: ${response.status} ${response.config.url}`);
        
        // Handle compressed responses
        if (response.data?.compressed) {
          return this.decompressResponse(response);
        }
        
        return response;
      },
      async (error) => {
        console.error(`❌ API Response Error: ${error.response?.status} ${error.config?.url}`);
        
        // Retry logic for failed requests
        if (this.shouldRetry(error)) {
          return this.retryRequest(error.config);
        }
        
        return Promise.reject(error);
      }
    );
  }

  private async monitorNetworkStatus() {
    NetInfo.addEventListener((state) => {
      this.isOnline = state.isConnected ?? false;
      console.log(`🌐 Network status: ${this.isOnline ? 'Online' : 'Offline'}`);
    });
  }

  private shouldRetry(error: any): boolean {
    if (!this.isOnline) return false;
    if (!error.config || error.config._retryCount >= this.config.retryAttempts) return false;
    
    // Retry on network errors or 5xx server errors
    return (
      !error.response ||
      error.response.status >= 500 ||
      error.code === 'NETWORK_ERROR' ||
      error.code === 'TIMEOUT'
    );
  }

  private async retryRequest(config: any): Promise<AxiosResponse> {
    config._retryCount = (config._retryCount || 0) + 1;
    
    // Exponential backoff
    const delay = Math.min(1000 * Math.pow(2, config._retryCount), 10000);
    await new Promise(resolve => setTimeout(resolve, delay));
    
    console.log(`🔄 Retrying request (attempt ${config._retryCount}): ${config.url}`);
    return this.client(config);
  }

  private async decompressResponse(response: AxiosResponse): Promise<AxiosResponse> {
    try {
      if (response.data.compressed && response.data.data) {
        // Decompress base64 gzipped data
        const compressed = atob(response.data.data);
        // Note: In a real React Native app, you'd use a proper gzip library
        // For now, we'll assume the data is already decompressed
        response.data = response.data.data;
      }
      return response;
    } catch (error) {
      console.error('❌ Failed to decompress response:', error);
      return response;
    }
  }

  // Health check
  async checkHealth(): Promise<any> {
    const response = await this.client.get('/api/mobile/health');
    return response.data;
  }

  // Chat endpoints
  async sendChatMessage(message: ChatMessage): Promise<ChatResponse> {
    const response = await this.client.post('/api/mobile/chat', {
      ...message,
      compress_response: true,
      minimal_response: true,
    });
    
    return response.data.compressed ? response.data.data : response.data;
  }

  async sendBatchRequests(requests: Array<{ type: string; data: any }>): Promise<any> {
    const response = await this.client.post('/api/mobile/batch', { requests });
    return response.data;
  }

  // Voice endpoints
  async sendVoiceConversation(request: VoiceConversationRequest): Promise<any> {
    const formData = new FormData();
    formData.append('audio', request.audio);
    if (request.session_id) formData.append('session_id', request.session_id);
    if (request.persona_id) formData.append('persona_id', request.persona_id);
    if (request.user_id) formData.append('user_id', request.user_id);

    const response = await this.client.post('/api/mobile/voice/conversation', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    
    return response.data;
  }

  // Sync endpoints
  async syncConversations(syncRequest: SyncRequest): Promise<any> {
    const response = await this.client.post('/api/mobile/sync/conversations', syncRequest);
    return response.data;
  }

  async getSyncStatus(userId: string): Promise<any> {
    const response = await this.client.get(`/api/mobile/sync/status?user_id=${userId}`);
    return response.data;
  }

  // Memory endpoints
  async searchMemory(query: string, limit: number = 10): Promise<any> {
    const response = await this.client.get(`/api/memory/search`, {
      params: { q: query, limit },
    });
    return response.data;
  }

  // Settings endpoints
  async getSettings(): Promise<any> {
    const response = await this.client.get('/api/settings');
    return response.data;
  }

  async updateSettings(settings: any): Promise<any> {
    const response = await this.client.post('/api/settings', settings);
    return response.data;
  }

  // Personas endpoints
  async getPersonas(): Promise<any> {
    const response = await this.client.get('/api/personas');
    return response.data;
  }

  // Themes endpoints
  async getThemes(): Promise<any> {
    const response = await this.client.get('/api/themes');
    return response.data;
  }

  // Notification endpoints
  async registerDeviceToken(deviceToken: string, userId: string = 'mobile_user'): Promise<any> {
    const response = await this.client.post('/api/mobile/notifications/register', {
      user_id: userId,
      device_token: deviceToken,
      platform: 'mobile',
      app_version: '1.0',
    });
    return response.data;
  }

  async sendTestNotification(userId: string = 'mobile_user'): Promise<any> {
    const response = await this.client.post('/api/mobile/notifications/test', {
      user_id: userId,
    });
    return response.data;
  }

  // Code execution endpoints
  async executeCode(code: string, language: string): Promise<any> {
    const response = await this.client.post('/api/code/execute', {
      code,
      language,
    });
    return response.data;
  }

  // Firelanes endpoints
  async getFirelanes(): Promise<any> {
    const response = await this.client.get('/api/firelane/firelanes');
    return response.data;
  }

  async triggerFirelane(firelaneId: string, data: any = {}): Promise<any> {
    const response = await this.client.post(`/api/firelane/trigger/${firelaneId}`, data);
    return response.data;
  }

  // Utility methods
  isConnected(): boolean {
    return this.isOnline;
  }

  async testConnection(): Promise<boolean> {
    try {
      await this.checkHealth();
      return true;
    } catch (error) {
      console.error('❌ Connection test failed:', error);
      return false;
    }
  }

  updateBaseURL(newBaseURL: string) {
    this.config.baseURL = newBaseURL;
    this.client.defaults.baseURL = newBaseURL;
    console.log(`📡 API base URL updated to: ${newBaseURL}`);
  }

  // Cache management
  async clearCache(): Promise<void> {
    try {
      await AsyncStorage.removeItem('api_cache');
      console.log('✅ API cache cleared');
    } catch (error) {
      console.error('❌ Failed to clear API cache:', error);
    }
  }

  // Get request statistics
  getRequestStats(): any {
    // This would track API usage statistics in a real implementation
    return {
      totalRequests: 0,
      successfulRequests: 0,
      failedRequests: 0,
      averageResponseTime: 0,
    };
  }
}

export default ApiService;
