import React, { useEffect } from 'react';
import { 
  SpeakerWaveIcon, 
  UserGroupIcon, 
  CheckCircleIcon 
} from '@heroicons/react/24/outline';
import clsx from 'clsx';
import { useChannelStore } from '../store/channelStore';
import { Channel } from '../types';
import LoadingSpinner from './LoadingSpinner';

interface ChannelListProps {
  onChannelSelect?: (channel: Channel) => void;
}

const ChannelList: React.FC<ChannelListProps> = ({ onChannelSelect }) => {
  const { 
    channels, 
    currentChannel, 
    isLoading, 
    error, 
    fetchChannels, 
    joinChannel,
    clearError 
  } = useChannelStore();

  useEffect(() => {
    fetchChannels();
  }, [fetchChannels]);

  const handleChannelClick = async (channel: Channel) => {
    try {
      clearError();
      await joinChannel(channel.id);
      onChannelSelect?.(channel);
    } catch (error) {
      console.error('Failed to join channel:', error);
    }
  };

  if (isLoading && channels.length === 0) {
    return (
      <div className="flex items-center justify-center py-8">
        <LoadingSpinner size="medium" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 bg-red-50 border border-red-200 rounded-lg">
        <p className="text-red-600 text-sm">{error}</p>
        <button 
          onClick={fetchChannels}
          className="mt-2 text-red-600 hover:text-red-800 text-sm underline"
        >
          Try again
        </button>
      </div>
    );
  }

  if (channels.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <SpeakerWaveIcon className="w-12 h-12 mx-auto mb-2 text-gray-300" />
        <p>No channels available</p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">Talk Group</h3>
      
      {channels.map((channel) => {
        const isSelected = currentChannel?.id === channel.id;
        
        return (
          <button
            key={channel.id}
            onClick={() => handleChannelClick(channel)}
            className={clsx(
              'w-full p-4 rounded-lg border-2 transition-all duration-200 text-left',
              isSelected
                ? 'border-primary-500 bg-primary-50'
                : 'border-gray-200 bg-white hover:border-primary-300 hover:bg-primary-25'
            )}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className={clsx(
                  'p-2 rounded-lg',
                  isSelected ? 'bg-primary-100' : 'bg-gray-100'
                )}>
                  <SpeakerWaveIcon className={clsx(
                    'w-5 h-5',
                    isSelected ? 'text-primary-600' : 'text-gray-600'
                  )} />
                </div>
                
                <div>
                  <h4 className={clsx(
                    'font-medium',
                    isSelected ? 'text-primary-800' : 'text-gray-800'
                  )}>
                    {channel.name}
                  </h4>
                  {channel.description && (
                    <p className={clsx(
                      'text-sm',
                      isSelected ? 'text-primary-600' : 'text-gray-600'
                    )}>
                      {channel.description}
                    </p>
                  )}
                </div>
              </div>
              
              <div className="flex items-center space-x-2">
                {/* User count */}
                <div className="flex items-center space-x-1 text-sm text-gray-500">
                  <UserGroupIcon className="w-4 h-4" />
                  <span>{channel.users_count}</span>
                </div>
                
                {/* Selected indicator */}
                {isSelected && (
                  <CheckCircleIcon className="w-5 h-5 text-primary-600" />
                )}
              </div>
            </div>
          </button>
        );
      })}
    </div>
  );
};

export default ChannelList;
