import React, { useState, useCallback } from 'react';
import { MicrophoneIcon } from '@heroicons/react/24/solid';
import clsx from 'clsx';
import { useAudioRecorder } from '../hooks/useAudioRecorder';
import { useChannelStore } from '../store/channelStore';
import apiService from '../services/api';

interface PTTButtonProps {
  onTransmissionStart?: () => void;
  onTransmissionEnd?: () => void;
  onError?: (error: string) => void;
  disabled?: boolean;
}

const PTTButton: React.FC<PTTButtonProps> = ({
  onTransmissionStart,
  onTransmissionEnd,
  onError,
  disabled = false
}) => {
  const { currentChannel } = useChannelStore();
  const { isRecording, startRecording, stopRecording, duration, error } = useAudioRecorder();
  const [isTransmitting, setIsTransmitting] = useState(false);

  const handleMouseDown = useCallback(async () => {
    if (disabled || !currentChannel || isRecording) return;

    try {
      await startRecording();
      onTransmissionStart?.();
    } catch (err: any) {
      onError?.(err.message || 'Failed to start recording');
    }
  }, [disabled, currentChannel, isRecording, startRecording, onTransmissionStart, onError]);

  const handleMouseUp = useCallback(async () => {
    if (!isRecording) return;

    try {
      setIsTransmitting(true);
      const audioData = await stopRecording();
      
      if (audioData && currentChannel) {
        // Send audio to backend
        await apiService.transmitAudio({
          channel_id: currentChannel.id,
          audio_data: audioData,
          duration: duration,
          format: 'webm'
        });
      }
      
      onTransmissionEnd?.();
    } catch (err: any) {
      onError?.(err.message || 'Failed to transmit audio');
    } finally {
      setIsTransmitting(false);
    }
  }, [isRecording, stopRecording, currentChannel, duration, onTransmissionEnd, onError]);

  const handleTouchStart = useCallback((e: React.TouchEvent) => {
    e.preventDefault();
    handleMouseDown();
  }, [handleMouseDown]);

  const handleTouchEnd = useCallback((e: React.TouchEvent) => {
    e.preventDefault();
    handleMouseUp();
  }, [handleMouseUp]);

  const isActive = isRecording || isTransmitting;
  const canTransmit = !disabled && currentChannel && !isTransmitting;

  return (
    <div className="flex flex-col items-center space-y-4">
      {/* PTT Button */}
      <button
        className={clsx(
          'ptt-button',
          isActive ? 'active' : 'inactive',
          !canTransmit && 'opacity-50 cursor-not-allowed'
        )}
        onMouseDown={canTransmit ? handleMouseDown : undefined}
        onMouseUp={canTransmit ? handleMouseUp : undefined}
        onMouseLeave={canTransmit ? handleMouseUp : undefined}
        onTouchStart={canTransmit ? handleTouchStart : undefined}
        onTouchEnd={canTransmit ? handleTouchEnd : undefined}
        disabled={!canTransmit}
      >
        <MicrophoneIcon className="w-12 h-12" />
      </button>

      {/* Status Text */}
      <div className="text-center">
        {isRecording && (
          <div className="text-red-600 font-semibold">
            <div className="flex items-center justify-center space-x-2">
              <div className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></div>
              <span>Speaking... ({duration.toFixed(1)}s)</span>
            </div>
            <div className="text-sm text-gray-600 mt-1">
              (Release to Stop)
            </div>
          </div>
        )}
        
        {isTransmitting && (
          <div className="text-blue-600 font-semibold">
            <div className="flex items-center justify-center space-x-2">
              <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
              <span>Transmitting...</span>
            </div>
          </div>
        )}
        
        {!isActive && !currentChannel && (
          <div className="text-gray-500">
            Select a channel to transmit
          </div>
        )}
        
        {!isActive && currentChannel && (
          <div className="text-gray-600">
            Hold to speak
          </div>
        )}
        
        {error && (
          <div className="text-red-600 text-sm">
            Error: {error}
          </div>
        )}
      </div>

      {/* Current Channel Display */}
      {currentChannel && (
        <div className="bg-gray-800 text-white px-4 py-2 rounded-full text-sm font-medium">
          {currentChannel.name}
        </div>
      )}
    </div>
  );
};

export default PTTButton;
