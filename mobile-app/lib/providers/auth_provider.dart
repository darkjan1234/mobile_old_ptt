import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/user.dart';
import '../services/api_service.dart';

class AuthProvider with ChangeNotifier {
  User? _user;
  String? _token;
  bool _isAuthenticated = false;
  bool _isLoading = false;
  String? _error;

  // Getters
  User? get user => _user;
  String? get token => _token;
  bool get isAuthenticated => _isAuthenticated;
  bool get isLoading => _isLoading;
  String? get error => _error;

  final ApiService _apiService = ApiService();

  AuthProvider() {
    _loadStoredAuth();
  }

  Future<void> _loadStoredAuth() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString('auth_token');
      final userJson = prefs.getString('user_data');

      if (token != null && userJson != null) {
        _token = token;
        _user = User.fromJson(_parseJson(userJson));
        _isAuthenticated = true;
        
        // Verify token is still valid
        await refreshUser();
      }
    } catch (e) {
      debugPrint('Error loading stored auth: $e');
      await _clearStoredAuth();
    }
    notifyListeners();
  }

  Map<String, dynamic> _parseJson(String jsonString) {
    // Simple JSON parsing - in production, use dart:convert
    // This is a simplified implementation
    return {};
  }

  Future<void> login(String username, String password, bool rememberMe) async {
    _setLoading(true);
    _clearError();

    try {
      final loginRequest = LoginRequest(
        username: username,
        password: password,
        rememberMe: rememberMe,
      );

      final response = await _apiService.login(loginRequest);
      
      _token = response.accessToken;
      _user = response.user;
      _isAuthenticated = true;

      // Store credentials if remember me is checked
      if (rememberMe) {
        await _storeAuth(response.accessToken, response.user);
      }

      _setLoading(false);
    } catch (e) {
      _setError(e.toString());
      _setLoading(false);
      rethrow;
    }
  }

  Future<void> logout() async {
    _setLoading(true);

    try {
      await _apiService.logout();
    } catch (e) {
      debugPrint('Logout error: $e');
    }

    await _clearStoredAuth();
    _user = null;
    _token = null;
    _isAuthenticated = false;
    _setLoading(false);
  }

  Future<void> refreshUser() async {
    if (_token == null) return;

    try {
      final user = await _apiService.getCurrentUser();
      _user = user;
      _isAuthenticated = true;
      notifyListeners();
    } catch (e) {
      debugPrint('Failed to refresh user: $e');
      await logout();
    }
  }

  Future<void> _storeAuth(String token, User user) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString('auth_token', token);
      await prefs.setString('user_data', user.toJson().toString());
    } catch (e) {
      debugPrint('Error storing auth: $e');
    }
  }

  Future<void> _clearStoredAuth() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove('auth_token');
      await prefs.remove('user_data');
    } catch (e) {
      debugPrint('Error clearing stored auth: $e');
    }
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
