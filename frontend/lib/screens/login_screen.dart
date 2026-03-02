import 'package:flutter/material.dart';
import 'package:pinput/pinput.dart';
import '../services/api_service.dart';

class LoginScreen extends StatefulWidget {
  const LoginScreen({super.key});

  @override
  State<LoginScreen> createState() => _LoginScreenState();
}

class _LoginScreenState extends State<LoginScreen> {
  final _phoneController = TextEditingController();
  String _selectedRole = 'customer';
  bool _showOTP = false;
  bool _isLoading = false;
  String _phoneNumber = '';

  // OTP Controller
  final _otpController = TextEditingController();

  // Roles
  final List<Map<String, dynamic>> roles = [
    {'value': 'customer', 'label': 'I want to order', 'icon': Icons.shopping_bag},
    {'value': 'vendor', 'label': 'I own a hotel', 'icon': Icons.store},
    {'value': 'rider', 'label': 'I want to deliver', 'icon': Icons.delivery_dining},
  ];

  Future<void> _requestOTP() async {
    if (_phoneController.text.length != 10) {
      _showError('Enter a valid 10-digit phone number');
      return;
    }

    setState(() => _isLoading = true);

    try {
      final response = await ApiService.requestOTP(_phoneController.text);
      
      print('OTP Response: $response');
      
      if (response.containsKey('debug_otp')) {
        // Development mode - show OTP for testing
        _showOTPDialog('Test OTP: ${response['debug_otp']}');
        
        setState(() {
          _phoneNumber = _phoneController.text;
          _showOTP = true;
          _isLoading = false;
        });
      } else if (!response.containsKey('error')) {
        setState(() {
          _phoneNumber = _phoneController.text;
          _showOTP = true;
          _isLoading = false;
        });
        
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('OTP sent! Check your phone (or console in development)'),
            backgroundColor: Colors.green,
          ),
        );
      } else {
        _showError(response['error'] ?? 'Failed to send OTP');
        setState(() => _isLoading = false);
      }
    } catch (e) {
      print('Exception in _requestOTP: $e');
      _showError('Failed to send OTP. Check your connection.');
      setState(() => _isLoading = false);
    }
  }

  Future<void> _verifyOTP() async {
    if (_otpController.text.length != 6) {
      _showError('Enter 6-digit OTP');
      return;
    }

    setState(() => _isLoading = true);

    try {
      print('Verifying OTP: ${_otpController.text} for phone: $_phoneNumber');
      
      final response = await ApiService.verifyOTP(
        _phoneNumber,
        _otpController.text,
        _selectedRole,
      );

      print('Verify OTP response: $response');

      if (response.containsKey('token')) {
        // Success! Show brief success message
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(
              content: Text('Login successful!'),
              backgroundColor: Colors.green,
              duration: Duration(seconds: 1),
            ),
          );
        }
        
        // Navigate directly to customer home
        if (mounted) {
          Navigator.pushReplacementNamed(context, '/customer-home');
        }
      } else {
        String errorMsg = 'Invalid OTP';
        if (response.containsKey('error')) {
          errorMsg = response['error'];
        } else if (response.containsKey('detail')) {
          errorMsg = response['detail'];
        }
        
        _showError(errorMsg);
        setState(() => _isLoading = false);
      }
    } catch (e) {
      print('Exception in _verifyOTP: $e');
      _showError('Verification failed: $e');
      setState(() => _isLoading = false);
    }
  }

  void _showOTPDialog(String message) {
    showDialog(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('OTP for Testing'),
        content: Text(message),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(ctx),
            child: const Text('OK'),
          ),
        ],
      ),
    );
  }

  void _showError(String message) {
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(message), backgroundColor: Colors.red),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Padding(
          padding: const EdgeInsets.all(24.0),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Header
              const Text(
                'KaLocal',
                style: TextStyle(
                  fontSize: 32,
                  fontWeight: FontWeight.bold,
                  color: Colors.green,
                ),
              ),
              const Text(
                'Menengai - Food delivered fast',
                style: TextStyle(fontSize: 16, color: Colors.grey),
              ),
              const SizedBox(height: 40),

              // Role Selection (only show before OTP)
              if (!_showOTP) ...[
                const Text(
                  'I am a:',
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.w500),
                ),
                const SizedBox(height: 16),
                
                // Custom role selector (no deprecation warnings)
                ...roles.map((role) => GestureDetector(
                  onTap: () {
                    setState(() => _selectedRole = role['value']);
                  },
                  child: Container(
                    margin: const EdgeInsets.only(bottom: 8),
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    decoration: BoxDecoration(
                      border: Border.all(
                        color: _selectedRole == role['value'] 
                            ? Colors.green 
                            : Colors.grey.shade300,
                        width: 2,
                      ),
                      borderRadius: BorderRadius.circular(8),
                      color: _selectedRole == role['value'] 
                          ? Colors.green.withOpacity(0.05) 
                          : Colors.white,
                    ),
                    child: Row(
                      children: [
                        Icon(
                          role['icon'],
                          color: _selectedRole == role['value'] 
                              ? Colors.green 
                              : Colors.grey.shade600,
                          size: 24,
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Text(
                            role['label'],
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: _selectedRole == role['value'] 
                                  ? FontWeight.w600 
                                  : FontWeight.normal,
                              color: _selectedRole == role['value'] 
                                  ? Colors.green.shade800 
                                  : Colors.black87,
                            ),
                          ),
                        ),
                        if (_selectedRole == role['value'])
                          const Icon(Icons.radio_button_checked, color: Colors.green)
                        else
                          const Icon(Icons.radio_button_unchecked, color: Colors.grey),
                      ],
                    ),
                  ),
                )),
                const SizedBox(height: 24),
              ],

              // Phone Input or OTP Input
              if (!_showOTP) ...[
                TextField(
                  controller: _phoneController,
                  keyboardType: TextInputType.phone,
                  decoration: InputDecoration(
                    labelText: 'Phone Number',
                    hintText: '07XXXXXXXX',
                    prefixIcon: const Icon(Icons.phone),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(8),
                    ),
                  ),
                ),
                const SizedBox(height: 24),
                SizedBox(
                  width: double.infinity,
                  height: 50,
                  child: ElevatedButton(
                    onPressed: _isLoading ? null : _requestOTP,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.green,
                      foregroundColor: Colors.white,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(8),
                      ),
                    ),
                    child: _isLoading
                        ? const CircularProgressIndicator(color: Colors.white)
                        : const Text(
                            'Get OTP',
                            style: TextStyle(fontSize: 16),
                          ),
                  ),
                ),
              ],

              // OTP Verification
              if (_showOTP) ...[
                const Text(
                  'Enter OTP sent to',
                  style: TextStyle(fontSize: 16),
                ),
                Text(
                  _phoneNumber,
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 24),
                Pinput(
                  controller: _otpController,
                  length: 6,
                  onCompleted: (pin) => _verifyOTP(),
                ),
                const SizedBox(height: 24),
                SizedBox(
                  width: double.infinity,
                  height: 50,
                  child: ElevatedButton(
                    onPressed: _isLoading ? null : _verifyOTP,
                    style: ElevatedButton.styleFrom(
                      backgroundColor: Colors.green,
                      foregroundColor: Colors.white,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(8),
                      ),
                    ),
                    child: _isLoading
                        ? const CircularProgressIndicator(color: Colors.white)
                        : const Text(
                            'Verify',
                            style: TextStyle(fontSize: 16),
                          ),
                  ),
                ),
                TextButton(
                  onPressed: () {
                    setState(() {
                      _showOTP = false;
                      _otpController.clear();
                    });
                  },
                  child: const Text('Wrong number? Edit'),
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}