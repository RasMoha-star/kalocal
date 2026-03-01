import 'package:flutter/material.dart';
import 'screens/login_screen.dart';
import 'screens/customer_home_screen.dart';

void main() {
  runApp(const KaLocalApp());
}

class KaLocalApp extends StatelessWidget {
  const KaLocalApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'KaLocal - Menengai',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        primarySwatch: Colors.green,
        useMaterial3: true,
      ),
      initialRoute: '/',
      routes: {
        '/': (context) => const LoginScreen(),
        '/customer-home': (context) => const CustomerHomeScreen(),
      },
    );
  }
}