import 'package:flutter/foundation.dart';
import 'package:record/record.dart';
import 'package:permission_handler/permission_handler.dart';
import 'dart:convert';
import 'dart:io';
import '../services/api_service.dart';

class AudioProvider with ChangeNotifier {
  bool _isRecording = false;
  bool _isTransmitting = false;
  double _recordingDuration = 0.0;
  String? _error;
  
  final AudioRecorder _audioRecorder = AudioRecorder();
  final ApiService _apiService = ApiService();

  // Getters
  bool get isRecording => _isRecording;
  bool get isTransmitting => _isTransmitting;
  double get recordingDuration => _recordingDuration;
  String? get error => _error;
  bool get isActive => _isRecording || _isTransmitting;

  Future<bool> _requestPermissions() async {
    final status = await Permission.microphone.request();
    return status == PermissionStatus.granted;
  }

  Future<void> startRecording() async {
    if (_isRecording || _isTransmitting) return;

    _clearError();

    try {
      // Request microphone permission
      final hasPermission = await _requestPermissions();
      if (!hasPermission) {
        _setError('Microphone permission denied');
        return;
      }

      // Check if recorder is available
      if (!await _audioRecorder.hasPermission()) {
        _setError('Microphone permission not available');
        return;
      }

      // Start recording
      await _audioRecorder.start(
        const RecordConfig(
          encoder: AudioEncoder.wav,
          sampleRate: 16000,
          bitRate: 128000,
          numChannels: 1,
        ),
        path: '/tmp/audio_recording.wav',
      );

      _isRecording = true;
      _recordingDuration = 0.0;
      
      // Start duration timer
      _startDurationTimer();
      
      notifyListeners();
    } catch (e) {
      _setError('Failed to start recording: $e');
    }
  }

  Future<void> stopRecording(String channelId) async {
    if (!_isRecording) return;

    try {
      // Stop recording
      final audioPath = await _audioRecorder.stop();
      _isRecording = false;
      
      if (audioPath != null) {
        _isTransmitting = true;
        notifyListeners();
        
        // Convert audio to base64 and transmit
        await _transmitAudio(audioPath, channelId);
      }
      
      _isTransmitting = false;
      _recordingDuration = 0.0;
      notifyListeners();
    } catch (e) {
      _isRecording = false;
      _isTransmitting = false;
      _setError('Failed to stop recording: $e');
      notifyListeners();
    }
  }

  Future<void> _transmitAudio(String audioPath, String channelId) async {
    try {
      // Read audio file
      final audioFile = File(audioPath);
      final audioBytes = await audioFile.readAsBytes();
      
      // Convert to base64
      final base64Audio = base64Encode(audioBytes);
      
      // Transmit to server
      await _apiService.transmitAudio(
        channelId: channelId,
        audioData: base64Audio,
        duration: _recordingDuration,
        format: 'wav',
      );
      
      // Clean up temporary file
      await audioFile.delete();
    } catch (e) {
      _setError('Failed to transmit audio: $e');
      rethrow;
    }
  }

  void _startDurationTimer() {
    // Simple timer implementation
    // In a real app, you might want to use a more sophisticated timer
    Future.doWhile(() async {
      if (!_isRecording) return false;
      
      await Future.delayed(const Duration(milliseconds: 100));
      _recordingDuration += 0.1;
      notifyListeners();
      
      return _isRecording;
    });
  }

  void _setError(String? error) {
    _error = error;
    notifyListeners();
  }

  void _clearError() {
    _error = null;
    notifyListeners();
  }

  void clearError() => _clearError();

  @override
  void dispose() {
    _audioRecorder.dispose();
    super.dispose();
  }
}
