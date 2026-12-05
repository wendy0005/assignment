import 'package:flutter/material.dart';

import 'screens/home_shell.dart';
import 'state/spending_store.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  final store = SpendingStore()..load();
  runApp(WhereDidMyMoneyGoApp(store: store));
}

class WhereDidMyMoneyGoApp extends StatelessWidget {
  const WhereDidMyMoneyGoApp({super.key, required this.store});

  final SpendingStore store;

  @override
  Widget build(BuildContext context) {
    const navy = Color(0xFF173D57);

    return MaterialApp(
      title: 'Where Did My Money Go?',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(
          seedColor: navy,
          primary: navy,
          surface: Colors.white,
        ),
        scaffoldBackgroundColor: const Color(0xFFFAFCFE),
        appBarTheme: const AppBarTheme(
          backgroundColor: navy,
          foregroundColor: Colors.white,
          elevation: 0,
          centerTitle: false,
        ),
        navigationBarTheme: NavigationBarThemeData(
          backgroundColor: Colors.white,
          indicatorColor: const Color(0xFFDCE5ED),
          labelTextStyle: WidgetStateProperty.resolveWith((states) {
            final selected = states.contains(WidgetState.selected);
            return TextStyle(
              fontWeight: selected ? FontWeight.w700 : FontWeight.w500,
              color: selected ? navy : const Color(0xFF5B6C7B),
              fontSize: 12,
            );
          }),
        ),
      ),
      home: HomeShell(store: store),
    );
  }
}
