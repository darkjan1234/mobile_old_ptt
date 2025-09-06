import 'dart:convert';
import 'package:http/http.dart' as http;

class ZelloService {
  static const String baseUrl = 'http://192.168.1.104:8001'; // Your computer's IP address
  
  String? _token;
  String? _sessionId;

  void setToken(String? token) {
    _token = token;
  }

  void setSessionId(String? sessionId) {
    _sessionId = sessionId;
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

  // Get real channels from Zello Work API
  Future<List<Map<String, dynamic>>> getChannels() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/channels/'),
        headers: _headers,
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is List) {
          return List<Map<String, dynamic>>.from(data);
        }
        return [];
      } else {
        throw Exception('Failed to get channels: ${response.statusCode}');
      }
    } catch (e) {
      print('Error getting channels: $e');
      // Return default channels if API fails
      return [
        {'id': '1', 'name': 'Everyone', 'users': 5, 'type': 'group'},
        {'id': '2', 'name': 'RCEU12', 'users': 5, 'type': 'group'},
      ];
    }
  }

  // Get real users from Zello Work API
  Future<List<Map<String, dynamic>>> getUsers() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/channels/1/users'), // Get users from default channel
        headers: _headers,
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is List) {
          return List<Map<String, dynamic>>.from(data);
        }
        return [];
      } else {
        throw Exception('Failed to get users: ${response.statusCode}');
      }
    } catch (e) {
      print('Error getting users: $e');
      // Return default users if API fails
      return [
        {'id': '1', 'name': 'admin', 'displayName': 'Half Stack', 'status': 'online', 'isAdmin': true},
        {'id': '2', 'name': 'e##', 'displayName': 'Ella', 'status': 'online', 'isAdmin': false},
        {'id': '3', 'name': 'echo', 'displayName': 'Echo', 'status': 'away', 'isAdmin': false},
        {'id': '4', 'name': 'jacky', 'displayName': 'Jacky', 'status': 'online', 'isAdmin': false},
        {'id': '5', 'name': 'toto', 'displayName': 'Toto', 'status': 'offline', 'isAdmin': false},
      ];
    }
  }

  // Join a channel
  Future<bool> joinChannel(String channelId) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/channels/$channelId/join'),
        headers: _headers,
      );

      return response.statusCode == 200;
    } catch (e) {
      print('Error joining channel: $e');
      return false;
    }
  }

  // Transmit audio to Zello
  Future<bool> transmitAudio({
    required String channelId,
    required String audioData,
    required double duration,
  }) async {
    try {
      final requestBody = {
        'channel_id': channelId,
        'audio_data': audioData,
        'duration': duration,
        'format': 'wav',
      };

      final response = await http.post(
        Uri.parse('$baseUrl/api/audio/transmit'),
        headers: _headers,
        body: jsonEncode(requestBody),
      );

      return response.statusCode == 200;
    } catch (e) {
      print('Error transmitting audio: $e');
      return false;
    }
  }

  // Get message history
  Future<List<Map<String, dynamic>>> getMessageHistory(String channelId) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/api/audio/recent/$channelId'),
        headers: _headers,
      );

      if (response.statusCode == 200) {
        final data = jsonDecode(response.body);
        if (data is List) {
          return List<Map<String, dynamic>>.from(data);
        }
        return [];
      } else {
        throw Exception('Failed to get message history: ${response.statusCode}');
      }
    } catch (e) {
      print('Error getting message history: $e');
      // Return default messages if API fails
      return [
        {
          'id': '1',
          'user': 'admin',
          'displayName': 'Half Stack',
          'message': 'Welcome to PTT System!',
          'time': '10:15 AM',
          'type': 'text'
        },
        {
          'id': '2',
          'user': 'echo',
          'displayName': 'Echo',
          'message': 'Audio message',
          'time': '10:18 AM',
          'type': 'audio',
          'duration': '00:05'
        },
      ];
    }
  }

  // Health check
  Future<bool> isConnected() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/health'),
      );
      return response.statusCode == 200;
    } catch (e) {
      print('Health check failed: $e');
      return false;
    }
  }
}
