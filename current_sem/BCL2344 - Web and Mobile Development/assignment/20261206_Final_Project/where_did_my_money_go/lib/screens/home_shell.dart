import 'package:flutter/material.dart';

import '../state/spending_store.dart';
import 'budget_screen.dart';
import 'diary_screen.dart';
import 'summary_screen.dart';

class HomeShell extends StatelessWidget {
  const HomeShell({super.key, required this.store});

  final SpendingStore store;

  @override
  Widget build(BuildContext context) {
    return ListenableBuilder(
      listenable: store,
      builder: (context, _) {
        final screens = [
          DiaryScreen(store: store),
          SummaryScreen(store: store),
          BudgetScreen(store: store),
        ];

        return Scaffold(
          body: IndexedStack(
            index: store.activeTabIndex,
            children: screens,
          ),
          bottomNavigationBar: NavigationBar(
            selectedIndex: store.activeTabIndex,
            onDestinationSelected: store.setActiveTab,
            destinations: const [
              NavigationDestination(
                icon: Icon(Icons.menu_book_outlined),
                selectedIcon: Icon(Icons.menu_book_rounded),
                label: 'Diary',
              ),
              NavigationDestination(
                icon: Icon(Icons.bar_chart_outlined),
                selectedIcon: Icon(Icons.bar_chart_rounded),
                label: 'Summary',
              ),
              NavigationDestination(
                icon: Icon(Icons.account_balance_wallet_outlined),
                selectedIcon: Icon(Icons.account_balance_wallet_rounded),
                label: 'Budget',
              ),
            ],
          ),
        );
      },
    );
  }
}
