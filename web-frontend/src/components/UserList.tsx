import React, { useEffect } from 'react';
import { 
  UserIcon, 
  MicrophoneIcon,
  ClockIcon 
} from '@heroicons/react/24/outline';
import clsx from 'clsx';
import { useChannelStore } from '../store/channelStore';
import { ChannelUser } from '../types';

const UserList: React.FC = () => {
  const { 
    currentChannel, 
    channelUsers, 
    fetchChannelUsers 
  } = useChannelStore();

  useEffect(() => {
    if (currentChannel) {
      fetchChannelUsers(currentChannel.id);
    }
  }, [currentChannel, fetchChannelUsers]);

  if (!currentChannel) {
    return (
      <div className="text-center py-8 text-gray-500">
        <UserIcon className="w-12 h-12 mx-auto mb-2 text-gray-300" />
        <p>Select a channel to see users</p>
      </div>
    );
  }

  if (channelUsers.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <UserIcon className="w-12 h-12 mx-auto mb-2 text-gray-300" />
        <p>No users in this channel</p>
      </div>
    );
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'online':
        return 'bg-green-500';
      case 'speaking':
        return 'bg-red-500 animate-pulse';
      case 'busy':
        return 'bg-yellow-500';
      case 'offline':
      default:
        return 'bg-gray-400';
    }
  };

  const getStatusIcon = (status: string) => {
    if (status === 'speaking') {
      return <MicrophoneIcon className="w-3 h-3 text-white" />;
    }
    return null;
  };

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Users ({channelUsers.length})
      </h3>
      
      {channelUsers.map((user: ChannelUser) => (
        <div
          key={user.id}
          className="flex items-center space-x-3 p-3 bg-white rounded-lg border border-gray-200"
        >
          {/* Avatar */}
          <div className="relative">
            <div className="w-10 h-10 bg-gray-200 rounded-full flex items-center justify-center">
              <UserIcon className="w-6 h-6 text-gray-600" />
            </div>
            
            {/* Status indicator */}
            <div className={clsx(
              'absolute -bottom-1 -right-1 w-4 h-4 rounded-full border-2 border-white flex items-center justify-center',
              getStatusColor(user.status)
            )}>
              {getStatusIcon(user.status)}
            </div>
          </div>
          
          {/* User info */}
          <div className="flex-1 min-w-0">
            <p className="font-medium text-gray-800 truncate">
              {user.display_name}
            </p>
            <p className="text-sm text-gray-500 truncate">
              @{user.username}
            </p>
          </div>
          
          {/* Status text */}
          <div className="text-right">
            <span className={clsx(
              'text-xs font-medium px-2 py-1 rounded-full',
              user.status === 'online' && 'bg-green-100 text-green-800',
              user.status === 'speaking' && 'bg-red-100 text-red-800',
              user.status === 'busy' && 'bg-yellow-100 text-yellow-800',
              user.status === 'offline' && 'bg-gray-100 text-gray-800'
            )}>
              {user.status === 'speaking' ? 'Speaking' : 
               user.status === 'online' ? 'Online' :
               user.status === 'busy' ? 'Busy' : 'Offline'}
            </span>
            
            {user.last_seen && user.status === 'offline' && (
              <div className="flex items-center space-x-1 text-xs text-gray-400 mt-1">
                <ClockIcon className="w-3 h-3" />
                <span>
                  {new Date(user.last_seen).toLocaleTimeString([], { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                  })}
                </span>
              </div>
            )}
          </div>
        </div>
      ))}
    </div>
  );
};

export default UserList;
