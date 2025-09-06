import React, { useState, useEffect } from 'react';
import { Mic, MicOff, Users, Radio, Settings, History, MessageSquare } from 'lucide-react';

interface Channel {
  id: string;
  name: string;
  users: number;
  type: 'group' | 'dynamic';
}

interface User {
  id: string;
  name: string;
  displayName: string;
  status: 'online' | 'away' | 'busy' | 'offline';
  isAdmin: boolean;
}

interface Message {
  id: string;
  user: string;
  displayName: string;
  message: string;
  time: string;
  type: 'text' | 'audio';
  duration?: string;
}

const PTTDashboard: React.FC = () => {
  const [selectedChannel, setSelectedChannel] = useState<string>('Everyone');
  const [isTransmitting, setIsTransmitting] = useState(false);
  const [isMuted, setIsMuted] = useState(false);
  const [activeTab, setActiveTab] = useState<'channels' | 'users' | 'history'>('channels');

  const channels: Channel[] = [
    { id: '1', name: 'Everyone', users: 5, type: 'group' },
    { id: '2', name: 'RCEU12', users: 5, type: 'group' },
  ];

  const users: User[] = [
    { id: '1', name: 'admin', displayName: 'Half Stack', status: 'online', isAdmin: true },
    { id: '2', name: 'e##', displayName: 'Ella', status: 'online', isAdmin: false },
    { id: '3', name: 'echo', displayName: 'Echo', status: 'away', isAdmin: false },
    { id: '4', name: 'jacky', displayName: 'Jacky', status: 'online', isAdmin: false },
    { id: '5', name: 'toto', displayName: 'Toto', status: 'offline', isAdmin: false },
  ];

  const messages: Message[] = [
    {
      id: '1',
      user: 'admin',
      displayName: 'Half Stack',
      message: 'Welcome to PTT System!',
      time: '10:15 AM',
      type: 'text'
    },
    {
      id: '2',
      user: 'echo',
      displayName: 'Echo',
      message: 'Audio message',
      time: '10:18 AM',
      type: 'audio',
      duration: '00:05'
    },
  ];

  const handlePTTStart = () => {
    if (!isMuted) {
      setIsTransmitting(true);
      // Start audio transmission
    }
  };

  const handlePTTEnd = () => {
    setIsTransmitting(false);
    // Stop audio transmission
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'online': return 'bg-green-500';
      case 'away': return 'bg-yellow-500';
      case 'busy': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 text-white">
      {/* Header */}
      <div className="bg-gray-800 border-b border-gray-700">
        <div className="flex items-center justify-between p-4">
          <div>
            <h1 className="text-xl font-bold">{selectedChannel}</h1>
            <p className="text-sm text-gray-400">
              {channels.find(c => c.name === selectedChannel)?.users} users
            </p>
          </div>
          <div className="flex items-center space-x-4">
            <button
              onClick={() => setIsMuted(!isMuted)}
              className={`p-2 rounded-full ${isMuted ? 'bg-red-600' : 'bg-gray-600'}`}
            >
              {isMuted ? <MicOff size={20} /> : <Mic size={20} />}
            </button>
            <button className="p-2 rounded-full bg-gray-600">
              <Settings size={20} />
            </button>
          </div>
        </div>

        {/* Status Bar */}
        <div className="bg-gray-700 px-4 py-2 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className={`w-2 h-2 rounded-full ${isTransmitting ? 'bg-red-500' : 'bg-green-500'}`}></div>
            <span className="text-sm">
              {isTransmitting ? 'Transmitting...' : 'Connected'}
            </span>
          </div>
          <span className="text-sm text-gray-400">Half Stack</span>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-gray-700">
          {[
            { id: 'channels', label: 'Channels', icon: Radio },
            { id: 'users', label: 'Users', icon: Users },
            { id: 'history', label: 'History', icon: History },
          ].map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              onClick={() => setActiveTab(id as any)}
              className={`flex items-center space-x-2 px-6 py-3 border-b-2 transition-colors ${
                activeTab === id
                  ? 'border-green-500 text-green-500'
                  : 'border-transparent text-gray-400 hover:text-white'
              }`}
            >
              <Icon size={16} />
              <span>{label}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Content Area */}
      <div className="flex-1 p-4">
        {activeTab === 'channels' && (
          <div className="space-y-2">
            {channels.map((channel) => (
              <div
                key={channel.id}
                onClick={() => setSelectedChannel(channel.name)}
                className={`p-4 rounded-lg cursor-pointer transition-colors ${
                  selectedChannel === channel.name
                    ? 'bg-green-600 border-2 border-green-400'
                    : 'bg-gray-800 hover:bg-gray-700'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <div className={`w-10 h-10 rounded-full flex items-center justify-center ${
                    selectedChannel === channel.name ? 'bg-green-500' : 'bg-gray-600'
                  }`}>
                    <Radio size={20} />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold">{channel.name}</h3>
                    <p className="text-sm text-gray-400">{channel.users} users online</p>
                  </div>
                  {selectedChannel === channel.name && (
                    <div className="text-green-400">✓</div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'users' && (
          <div className="space-y-2">
            {users.map((user) => (
              <div key={user.id} className="p-4 bg-gray-800 rounded-lg">
                <div className="flex items-center space-x-3">
                  <div className="relative">
                    <div className="w-10 h-10 bg-gray-600 rounded-full flex items-center justify-center">
                      <Users size={20} />
                    </div>
                    <div className={`absolute -bottom-1 -right-1 w-3 h-3 rounded-full border-2 border-gray-800 ${getStatusColor(user.status)}`}></div>
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center space-x-2">
                      <h3 className="font-semibold">{user.displayName}</h3>
                      {user.isAdmin && (
                        <span className="px-2 py-1 text-xs bg-orange-600 rounded-full">ADMIN</span>
                      )}
                    </div>
                    <p className="text-sm text-gray-400 capitalize">{user.status}</p>
                  </div>
                  {user.status === 'online' && (
                    <button className="p-2 text-gray-400 hover:text-white">
                      <MessageSquare size={16} />
                    </button>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}

        {activeTab === 'history' && (
          <div className="space-y-4">
            {messages.length === 0 ? (
              <div className="text-center py-12">
                <History size={64} className="mx-auto text-gray-600 mb-4" />
                <h3 className="text-lg text-gray-400 mb-2">No messages yet</h3>
                <p className="text-gray-500">Start a conversation by sending a voice message</p>
              </div>
            ) : (
              messages.map((message) => (
                <div key={message.id} className="p-4 bg-gray-800 rounded-lg">
                  <div className="flex items-start space-x-3">
                    <div className="w-8 h-8 bg-gray-600 rounded-full flex items-center justify-center">
                      <Users size={16} />
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-1">
                        <span className="font-semibold text-sm">{message.displayName}</span>
                        <span className="text-xs text-gray-400">{message.time}</span>
                        {message.type === 'audio' && (
                          <span className="px-2 py-1 text-xs bg-green-600 rounded-full flex items-center space-x-1">
                            <Mic size={10} />
                            <span>{message.duration}</span>
                          </span>
                        )}
                      </div>
                      {message.type === 'text' ? (
                        <p className="text-sm">{message.message}</p>
                      ) : (
                        <div className="flex items-center space-x-2 p-2 bg-gray-700 rounded">
                          <button className="w-8 h-8 bg-green-600 rounded-full flex items-center justify-center">
                            <div className="w-0 h-0 border-l-4 border-l-white border-t-2 border-t-transparent border-b-2 border-b-transparent ml-1"></div>
                          </button>
                          <span className="text-sm">Voice Message</span>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        )}
      </div>

      {/* PTT Button Area */}
      <div className="bg-gray-800 p-6 border-t border-gray-700">
        <div className="text-center mb-4">
          <div className="inline-flex items-center space-x-2 px-4 py-2 bg-gray-700 rounded-full">
            <Radio size={16} className="text-green-500" />
            <span className="text-sm">{selectedChannel}</span>
          </div>
        </div>

        <div className="flex justify-center mb-4">
          <button
            onMouseDown={handlePTTStart}
            onMouseUp={handlePTTEnd}
            onMouseLeave={handlePTTEnd}
            disabled={isMuted}
            className={`w-32 h-32 rounded-full flex items-center justify-center transition-all duration-150 ${
              isMuted
                ? 'bg-gray-600 cursor-not-allowed'
                : isTransmitting
                ? 'bg-red-600 shadow-lg shadow-red-600/50 scale-110'
                : 'bg-green-600 hover:bg-green-500 shadow-lg shadow-green-600/30'
            }`}
          >
            {isMuted ? <MicOff size={48} /> : <Mic size={48} />}
          </button>
        </div>

        <div className="text-center">
          <p className={`text-sm ${isMuted ? 'text-red-400' : isTransmitting ? 'text-red-400' : 'text-gray-400'}`}>
            {isMuted 
              ? 'Microphone is muted'
              : isTransmitting 
                ? 'Release to stop talking'
                : 'Hold to talk'
            }
          </p>
        </div>
      </div>
    </div>
  );
};

export default PTTDashboard;
