import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:frontend/main.dart';

void main() {
  testWidgets('Counter increments smoke test', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const KaLocalApp()); // Changed from MyApp to KaLocalApp

    // Verify that our app starts with the login screen
    expect(find.text('KaLocal'), findsOneWidget);
    expect(find.text('Menengai - Food delivered fast'), findsOneWidget);
  });
}