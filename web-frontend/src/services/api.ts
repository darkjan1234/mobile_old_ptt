import axios, { AxiosInstance, AxiosResponse } from 'axios';
import { 
  LoginRequest, 
  LoginResponse, 
  User, 
  ChannelListResponse, 
  ChannelUsersResponse,
  AudioTransmissionRequest,
  RecentTransmissionsResponse,
  Channel
} from '../types';

class ApiService {
  private api: AxiosInstance;
  private baseURL: string;

  constructor() {
    this.baseURL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    
    this.api = axios.create({
      baseURL: this.baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.api.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('auth_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor to handle errors
    this.api.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token expired or invalid
          localStorage.removeItem('auth_token');
          localStorage.removeItem('user_data');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  // Authentication endpoints
  async login(credentials: LoginRequest): Promise<LoginResponse> {
    const response: AxiosResponse<LoginResponse> = await this.api.post('/api/auth/login', credentials);
    return response.data;
  }

  async logout(): Promise<void> {
    await this.api.post('/api/auth/logout');
  }

  async getCurrentUser(): Promise<User> {
    const response: AxiosResponse<User> = await this.api.get('/api/auth/me');
    return response.data;
  }

  async getAuthStatus(): Promise<any> {
    const response = await this.api.get('/api/auth/status');
    return response.data;
  }

  // Channel endpoints
  async getChannels(): Promise<ChannelListResponse> {
    const response: AxiosResponse<ChannelListResponse> = await this.api.get('/api/channels/');
    return response.data;
  }

  async getChannelDetails(channelId: string): Promise<Channel> {
    const response: AxiosResponse<Channel> = await this.api.get(`/api/channels/${channelId}`);
    return response.data;
  }

  async getChannelUsers(channelId: string): Promise<ChannelUsersResponse> {
    const response: AxiosResponse<ChannelUsersResponse> = await this.api.get(`/api/channels/${channelId}/users`);
    return response.data;
  }

  async joinChannel(channelId: string): Promise<any> {
    const response = await this.api.post(`/api/channels/${channelId}/join`);
    return response.data;
  }

  async leaveChannel(channelId: string): Promise<any> {
    const response = await this.api.post(`/api/channels/${channelId}/leave`);
    return response.data;
  }

  async getChannelStatus(channelId: string): Promise<any> {
    const response = await this.api.get(`/api/channels/${channelId}/status`);
    return response.data;
  }

  // Audio endpoints
  async transmitAudio(transmission: AudioTransmissionRequest): Promise<any> {
    const response = await this.api.post('/api/audio/transmit', transmission);
    return response.data;
  }

  async uploadAudioFile(channelId: string, audioFile: File): Promise<any> {
    const formData = new FormData();
    formData.append('audio_file', audioFile);
    formData.append('channel_id', channelId);

    const response = await this.api.post('/api/audio/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }

  async getAudioInfo(audioData: string): Promise<any> {
    const response = await this.api.get('/api/audio/info', {
      params: { audio_data: audioData }
    });
    return response.data;
  }

  async getRecentTransmissions(channelId: string, limit: number = 20): Promise<RecentTransmissionsResponse> {
    const response: AxiosResponse<RecentTransmissionsResponse> = await this.api.get(
      `/api/audio/recent/${channelId}`,
      { params: { limit } }
    );
    return response.data;
  }

  async getTransmissionDetails(transmissionId: string): Promise<any> {
    const response = await this.api.get(`/api/audio/transmission/${transmissionId}`);
    return response.data;
  }

  // Health check
  async healthCheck(): Promise<any> {
    const response = await this.api.get('/health');
    return response.data;
  }

  // Get WebSocket URL
  getWebSocketUrl(): string {
    const wsProtocol = this.baseURL.startsWith('https') ? 'wss' : 'ws';
    const wsBaseUrl = this.baseURL.replace(/^https?/, wsProtocol);
    return `${wsBaseUrl}/ws/connect`;
  }
}

export const apiService = new ApiService();
export default apiService;
