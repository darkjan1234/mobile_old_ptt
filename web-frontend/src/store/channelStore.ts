import { create } from 'zustand';
import { ChannelState, Channel, ChannelUser } from '../types';
import apiService from '../services/api';

interface ChannelStore extends ChannelState {
  fetchChannels: () => Promise<void>;
  setCurrentChannel: (channel: Channel | null) => void;
  joinChannel: (channelId: string) => Promise<void>;
  leaveChannel: () => Promise<void>;
  fetchChannelUsers: (channelId: string) => Promise<void>;
  updateUserStatus: (userId: string, status: string) => void;
  addUser: (user: ChannelUser) => void;
  removeUser: (userId: string) => void;
  clearError: () => void;
  setLoading: (loading: boolean) => void;
}

export const useChannelStore = create<ChannelStore>((set, get) => ({
  channels: [],
  currentChannel: null,
  channelUsers: [],
  isLoading: false,
  error: null,

  fetchChannels: async () => {
    set({ isLoading: true, error: null });
    
    try {
      const response = await apiService.getChannels();
      set({
        channels: response.channels,
        isLoading: false,
        error: null
      });
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Failed to fetch channels';
      set({
        channels: [],
        isLoading: false,
        error: errorMessage
      });
    }
  },

  setCurrentChannel: (channel: Channel | null) => {
    set({ currentChannel: channel, channelUsers: [] });
  },

  joinChannel: async (channelId: string) => {
    set({ isLoading: true, error: null });
    
    try {
      // Find the channel
      const { channels } = get();
      const channel = channels.find(c => c.id === channelId);
      
      if (!channel) {
        throw new Error('Channel not found');
      }

      // Join the channel via API
      await apiService.joinChannel(channelId);
      
      // Set as current channel
      set({
        currentChannel: channel,
        isLoading: false,
        error: null
      });

      // Fetch channel users
      await get().fetchChannelUsers(channelId);
      
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Failed to join channel';
      set({
        isLoading: false,
        error: errorMessage
      });
      throw error;
    }
  },

  leaveChannel: async () => {
    const { currentChannel } = get();
    if (!currentChannel) return;

    set({ isLoading: true, error: null });
    
    try {
      await apiService.leaveChannel(currentChannel.id);
      set({
        currentChannel: null,
        channelUsers: [],
        isLoading: false,
        error: null
      });
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Failed to leave channel';
      set({
        isLoading: false,
        error: errorMessage
      });
    }
  },

  fetchChannelUsers: async (channelId: string) => {
    try {
      const response = await apiService.getChannelUsers(channelId);
      set({
        channelUsers: response.users,
        error: null
      });
    } catch (error: any) {
      const errorMessage = error.response?.data?.detail || 'Failed to fetch channel users';
      set({
        channelUsers: [],
        error: errorMessage
      });
    }
  },

  updateUserStatus: (userId: string, status: string) => {
    set(state => ({
      channelUsers: state.channelUsers.map(user =>
        user.id === userId
          ? { ...user, status: status as any }
          : user
      )
    }));
  },

  addUser: (user: ChannelUser) => {
    set(state => {
      const existingUser = state.channelUsers.find(u => u.id === user.id);
      if (existingUser) {
        return {
          channelUsers: state.channelUsers.map(u =>
            u.id === user.id ? user : u
          )
        };
      } else {
        return {
          channelUsers: [...state.channelUsers, user]
        };
      }
    });
  },

  removeUser: (userId: string) => {
    set(state => ({
      channelUsers: state.channelUsers.filter(user => user.id !== userId)
    }));
  },

  clearError: () => {
    set({ error: null });
  },

  setLoading: (loading: boolean) => {
    set({ isLoading: loading });
  }
}));
