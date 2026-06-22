import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'providers/theme_provider.dart';
import 'screens/home_screen.dart';
import 'services/api_service.dart';

void main() {
  runApp(const ZertexApp());
}

class ZertexApp extends StatelessWidget {
  const ZertexApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => ThemeProvider()),
        Provider<ApiService>(create: (_) => ApiService()),
      ],
      child: Consumer<ThemeProvider>(
        builder: (_, tp, __) => MaterialApp(
          title: 'Zertex',
          debugShowCheckedModeBanner: false,
          theme: tp.themeData,
          home: const HomeScreen(),
        ),
      ),
    );
  }
}
