import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';
import '../models/vendor_model.dart';

class ApiService {
  static const String baseUrl = 'http://192.168.100.17:8000';
  
  // Token keys
  static const String _tokenKey = 'auth_token';
  static const String _roleKey = 'user_role';

  // Store auth token
  static Future<void> saveToken(String token) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_tokenKey, token);
      // Removed print statement
    } catch (e) {
      // Removed print statement
    }
  }

  static Future<String?> getToken() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final token = prefs.getString(_tokenKey);
      return token;
    } catch (e) {
      return null;
    }
  }

  // Store user role
  static Future<void> saveUserRole(String role) async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_roleKey, role);
      // Removed print statement
    } catch (e) {
      // Removed print statement
    }
  }

  static Future<String?> getUserRole() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      return prefs.getString(_roleKey);
    } catch (e) {
      return null;
    }
  }

  // Request OTP
  static Future<Map<String, dynamic>> requestOTP(String phoneNumber) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/auth/request_otp/'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'phone_number': phoneNumber}),
      );
      
      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        return {'error': 'Server error: ${response.statusCode}'};
      }
    } catch (e) {
      return {'error': 'Connection failed'};
    }
  }

  // Verify OTP
  static Future<Map<String, dynamic>> verifyOTP(
      String phoneNumber, String otp, String role) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/api/auth/verify_otp/'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'phone_number': phoneNumber,
          'otp': otp,
          'role': role,
        }),
      );

      final data = jsonDecode(response.body);
      
      if (response.statusCode == 200 && data.containsKey('token')) {
        // Save token immediately
        await saveToken(data['token']);
        await saveUserRole(data['role']);
      }
      
      return data;
    } catch (e) {
      return {'error': 'Connection failed'};
    }
  }

  // Get nearby vendors
  static Future<List<VendorModel>> getNearbyVendors(double lat, double lng) async {
    try {
      final token = await getToken();
      if (token == null) {
        throw Exception('Not authenticated');
      }
      
      final url = '$baseUrl/api/vendors/?lat=$lat&lng=$lng';
      
      final headers = {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      };
      
      final response = await http.get(
        Uri.parse(url),
        headers: headers,
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        return data.map((json) => VendorModel.fromJson(json)).toList();
      } else if (response.statusCode == 401) {
        // Token might be expired - clear it
        final prefs = await SharedPreferences.getInstance();
        await prefs.remove(_tokenKey);
        throw Exception('Session expired. Please login again.');
      } else {
        throw Exception('Failed to load vendors: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Failed to load vendors');
    }
  }

  // Get vendor menu
  static Future<List<Map<String, dynamic>>> getVendorMenu(int vendorId) async {
    try {
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');

      final response = await http.get(
        Uri.parse('$baseUrl/api/menu/?vendor_id=$vendorId'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
      );

      if (response.statusCode == 200) {
        return List<Map<String, dynamic>>.from(jsonDecode(response.body));
      } else {
        throw Exception('Failed to load menu');
      }
    } catch (e) {
      throw Exception('Failed to load menu');
    }
  }

  // Get current user
  static Future<Map<String, dynamic>> getCurrentUser() async {
    try {
      final token = await getToken();
      if (token == null) throw Exception('Not authenticated');
      
      final response = await http.get(
        Uri.parse('$baseUrl/api/auth/me/'),
        headers: {
          'Content-Type': 'application/json',
          'Authorization': 'Bearer $token',
        },
      );
      
      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        throw Exception('Failed to get user data');
      }
    } catch (e) {
      return {};
    }
  }

  // Logout
  static Future<void> logout() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.remove(_tokenKey);
      await prefs.remove(_roleKey);
    } catch (e) {
      // Silently fail on logout
    }
  }
}
// Create order
static Future<Map<String, dynamic>> createOrder(Map<String, dynamic> orderData) async {
  try {
    final token = await getToken();
    if (token == null) throw Exception('Not authenticated');

    final response = await http.post(
      Uri.parse('$baseUrl/api/orders/'),
      headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer $token',
      },
      body: jsonEncode(orderData),
    );

    if (response.statusCode == 200 || response.statusCode == 201) {
      return jsonDecode(response.body);
    } else {
      throw Exception('Failed to create order: ${response.statusCode}');
    }
  } catch (e) {
    throw Exception('Failed to create order');
  }
}