// User types
export interface User {
  id: string;
  username: string;
  display_name: string;
  email?: string;
  avatar_url?: string;
  status: 'online' | 'offline' | 'busy';
}

// Authentication types
export interface LoginRequest {
  username: string;
  password: string;
  remember_me: boolean;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

// Channel types
export interface Channel {
  id: string;
  name: string;
  description?: string;
  type: 'group' | 'direct' | 'broadcast';
  users_count: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface ChannelUser {
  id: string;
  username: string;
  display_name: string;
  status: 'online' | 'offline' | 'busy' | 'speaking';
  last_seen?: string;
}

// Audio types
export interface AudioTransmission {
  id: string;
  channel_id: string;
  user_id: string;
  username: string;
  display_name: string;
  duration: number;
  timestamp: string;
  audio_url?: string;
  status: 'recording' | 'completed' | 'failed';
}

export interface AudioTransmissionRequest {
  channel_id: string;
  audio_data: string; // base64 encoded
  duration: number;
  format: string;
}

// WebSocket types
export interface WebSocketMessage {
  type: string;
  data: any;
  timestamp: string;
}

export interface AudioStreamMessage {
  type: 'audio_stream';
  channel_id: string;
  user_id: string;
  username: string;
  audio_data: string;
  chunk_index: number;
  total_chunks: number;
  transmission_id: string;
}

export interface ChannelStatusMessage {
  type: 'channel_status';
  channel_id: string;
  users_online: number;
  active_transmission?: string;
}

export interface UserStatusMessage {
  type: 'user_status';
  user_id: string;
  username: string;
  status: 'online' | 'offline' | 'busy' | 'speaking';
  channel_id?: string;
}

// API Response types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

export interface ChannelListResponse {
  channels: Channel[];
  total: number;
}

export interface ChannelUsersResponse {
  users: ChannelUser[];
  total: number;
}

export interface RecentTransmissionsResponse {
  transmissions: AudioTransmission[];
  total: number;
}

// App state types
export interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
}

export interface ChannelState {
  channels: Channel[];
  currentChannel: Channel | null;
  channelUsers: ChannelUser[];
  isLoading: boolean;
  error: string | null;
}

export interface AudioState {
  isRecording: boolean;
  isPlaying: boolean;
  currentTransmission: AudioTransmission | null;
  recentTransmissions: AudioTransmission[];
  error: string | null;
}

export interface WebSocketState {
  isConnected: boolean;
  connectionError: string | null;
  lastMessage: WebSocketMessage | null;
}
