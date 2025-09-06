import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/user.dart';
import '../models/channel.dart';

class ApiService {
  static const String baseUrl = 'http://192.168.1.104:8001'; // Your computer's IP address
  
  String? _token;

  void setToken(String? token) {
    _token = token;
  }

  Map<String, String> get _headers {
    final headers = {
      'Content-Type': 'application/json',
    };
    
    if (_token != null) {
      headers['Authorization'] = 'Bearer $_token';
    }
    
    return headers;
  }

  // Authentication endpoints
  Future<LoginResponse> login(LoginRequest request) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/auth/login'),
      headers: _headers,
      body: jsonEncode(request.toJson()),
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      final loginResponse = LoginResponse.fromJson(data);
      setToken(loginResponse.accessToken);
      return loginResponse;
    } else {
      final error = jsonDecode(response.body);
      throw Exception(error['detail'] ?? 'Login failed');
    }
  }

  Future<void> logout() async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/auth/logout'),
      headers: _headers,
    );

    if (response.statusCode != 200) {
      throw Exception('Logout failed');
    }
    
    setToken(null);
  }

  Future<User> getCurrentUser() async {
    final response = await http.get(
      Uri.parse('$baseUrl/api/auth/me'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return User.fromJson(data);
    } else {
      throw Exception('Failed to get user info');
    }
  }

  // Channel endpoints
  Future<ChannelListResponse> getChannels() async {
    final response = await http.get(
      Uri.parse('$baseUrl/api/channels/'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return ChannelListResponse.fromJson(data);
    } else {
      throw Exception('Failed to get channels');
    }
  }

  Future<Channel> getChannelDetails(String channelId) async {
    final response = await http.get(
      Uri.parse('$baseUrl/api/channels/$channelId'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return Channel.fromJson(data);
    } else {
      throw Exception('Failed to get channel details');
    }
  }

  Future<ChannelUsersResponse> getChannelUsers(String channelId) async {
    final response = await http.get(
      Uri.parse('$baseUrl/api/channels/$channelId/users'),
      headers: _headers,
    );

    if (response.statusCode == 200) {
      final data = jsonDecode(response.body);
      return ChannelUsersResponse.fromJson(data);
    } else {
      throw Exception('Failed to get channel users');
    }
  }

  Future<void> joinChannel(String channelId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/channels/$channelId/join'),
      headers: _headers,
    );

    if (response.statusCode != 200) {
      throw Exception('Failed to join channel');
    }
  }

  Future<void> leaveChannel(String channelId) async {
    final response = await http.post(
      Uri.parse('$baseUrl/api/channels/$channelId/leave'),
      headers: _headers,
    );

    if (response.statusCode != 200) {
      throw Exception('Failed to leave channel');
    }
  }

  // Audio endpoints
  Future<Map<String, dynamic>> transmitAudio({
    required String channelId,
    required String audioData,
    required double duration,
    String format = 'wav',
  }) async {
    final requestBody = {
      'channel_id': channelId,
      'audio_data': audioData,
      'duration': duration,
      'format': format,
    };

    final response = await http.post(
      Uri.parse('$baseUrl/api/audio/transmit'),
      headers: _headers,
      body: jsonEncode(requestBody),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      final error = jsonDecode(response.body);
      throw Exception(error['detail'] ?? 'Failed to transmit audio');
    }
  }

  // Health check
  Future<Map<String, dynamic>> healthCheck() async {
    final response = await http.get(
      Uri.parse('$baseUrl/health'),
    );

    if (response.statusCode == 200) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Health check failed');
    }
  }

  // WebSocket URL
  String getWebSocketUrl() {
    return baseUrl.replaceFirst('http', 'ws') + '/ws/connect';
  }
}
