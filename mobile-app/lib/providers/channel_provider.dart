import 'package:flutter/foundation.dart';
import '../models/channel.dart';
import '../services/api_service.dart';

class ChannelProvider with ChangeNotifier {
  List<Channel> _channels = [];
  Channel? _currentChannel;
  List<ChannelUser> _channelUsers = [];
  bool _isLoading = false;
  String? _error;

  // Getters
  List<Channel> get channels => _channels;
  Channel? get currentChannel => _currentChannel;
  List<ChannelUser> get channelUsers => _channelUsers;
  bool get isLoading => _isLoading;
  String? get error => _error;

  final ApiService _apiService = ApiService();

  Future<void> fetchChannels() async {
    _setLoading(true);
    _clearError();

    try {
      final response = await _apiService.getChannels();
      _channels = response.channels;
      _setLoading(false);
    } catch (e) {
      _setError(e.toString());
      _setLoading(false);
    }
  }

  Future<void> joinChannel(String channelId) async {
    _setLoading(true);
    _clearError();

    try {
      // Find the channel
      final channel = _channels.firstWhere(
        (c) => c.id == channelId,
        orElse: () => throw Exception('Channel not found'),
      );

      // Join the channel via API
      await _apiService.joinChannel(channelId);
      
      // Set as current channel
      _currentChannel = channel;
      
      // Fetch channel users
      await fetchChannelUsers(channelId);
      
      _setLoading(false);
    } catch (e) {
      _setError(e.toString());
      _setLoading(false);
      rethrow;
    }
  }

  Future<void> leaveChannel() async {
    if (_currentChannel == null) return;

    _setLoading(true);
    _clearError();

    try {
      await _apiService.leaveChannel(_currentChannel!.id);
      _currentChannel = null;
      _channelUsers = [];
      _setLoading(false);
    } catch (e) {
      _setError(e.toString());
      _setLoading(false);
    }
  }

  Future<void> fetchChannelUsers(String channelId) async {
    try {
      final response = await _apiService.getChannelUsers(channelId);
      _channelUsers = response.users;
      notifyListeners();
    } catch (e) {
      _setError(e.toString());
    }
  }

  void updateUserStatus(String userId, String status) {
    final userIndex = _channelUsers.indexWhere((user) => user.id == userId);
    if (userIndex != -1) {
      _channelUsers[userIndex] = _channelUsers[userIndex].copyWith(status: status);
      notifyListeners();
    }
  }

  void addUser(ChannelUser user) {
    final existingIndex = _channelUsers.indexWhere((u) => u.id == user.id);
    if (existingIndex != -1) {
      _channelUsers[existingIndex] = user;
    } else {
      _channelUsers.add(user);
    }
    notifyListeners();
  }

  void removeUser(String userId) {
    _channelUsers.removeWhere((user) => user.id == userId);
    notifyListeners();
  }

  void setCurrentChannel(Channel? channel) {
    _currentChannel = channel;
    _channelUsers = [];
    notifyListeners();
  }

  void _setLoading(bool loading) {
    _isLoading = loading;
    notifyListeners();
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
}
