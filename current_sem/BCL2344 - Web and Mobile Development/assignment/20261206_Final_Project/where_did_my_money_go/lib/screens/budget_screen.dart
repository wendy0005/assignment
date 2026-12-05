import 'package:flutter/material.dart';

import '../services/spending_calculator.dart';
import '../state/spending_store.dart';
import '../utils/currency_format.dart';
import '../utils/week_utils.dart';
import '../widgets/week_selector_bar.dart';

class BudgetScreen extends StatelessWidget {
  const BudgetScreen({super.key, required this.store});

  final SpendingStore store;

  Future<void> _showBudgetDialog(BuildContext context) async {
    final existingSen = store.weeklyBudgetSen;
    final initialText = existingSen != null
        ? '${existingSen ~/ 100}.${(existingSen % 100).toString().padLeft(2, '0')}'
        : '';
    final controller = TextEditingController(text: initialText);
    final formKey = GlobalKey<FormState>();

    final result = await showDialog<int?>(
      context: context,
      builder: (context) => AlertDialog(
        title: Text(
          existingSen == null ? 'Set Weekly Budget' : 'Edit Weekly Budget',
        ),
        content: Form(
          key: formKey,
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text(
                'This weekly spending limit applies across all displayed weeks.',
                style: TextStyle(fontSize: 13, color: Color(0xFF5B6C7B)),
              ),
              const SizedBox(height: 12),
              TextFormField(
                controller: controller,
                autofocus: true,
                keyboardType: const TextInputType.numberWithOptions(
                  decimal: true,
                ),
                decoration: const InputDecoration(
                  prefixText: 'RM ',
                  labelText: 'Weekly limit',
                  hintText: '200.00',
                  border: OutlineInputBorder(),
                ),
                validator: (value) => validateAndParseMyr(value ?? '').error,
              ),
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(null),
            child: const Text('Cancel'),
          ),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: const Color(0xFF173D57),
            ),
            onPressed: () {
              if (formKey.currentState?.validate() ?? false) {
                final parsed = validateAndParseMyr(controller.text);
                Navigator.of(context).pop(parsed.amountSen);
              }
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );

    if (result != null) {
      await store.setWeeklyBudget(result);
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Weekly budget updated to ${formatMyr(result)}'),
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final status = store.budgetStatus;
    final weekRange = formatWeekRange(store.selectedWeekStart);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Weekly Budget'),
      ),
      body: store.isLoading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 32),
              children: [
                WeekSelectorBar(
                  weekStart: store.selectedWeekStart,
                  onPrevious: store.previousWeek,
                  onNext: store.nextWeek,
                  canGoNext: store.canGoNextWeek,
                  onResetToCurrentWeek: () => store.selectWeek(DateTime.now()),
                ),
                const SizedBox(height: 14),
                if (status.alertLevel == BudgetAlertLevel.unset)
                  _UnsetBudgetCard(
                    spentSen: status.spentSen,
                    weekRange: weekRange,
                    onSetBudget: () => _showBudgetDialog(context),
                  )
                else
                  _ActiveBudgetCard(
                    status: status,
                    weekRange: weekRange,
                    onEditBudget: () => _showBudgetDialog(context),
                    onClearBudget: () async {
                      await store.clearWeeklyBudget();
                      if (context.mounted) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          const SnackBar(
                            content: Text('Weekly budget cleared'),
                            behavior: SnackBarBehavior.floating,
                          ),
                        );
                      }
                    },
                  ),
                const SizedBox(height: 14),
                Container(
                  padding: const EdgeInsets.all(14),
                  decoration: BoxDecoration(
                    color: const Color(0xFFF7F9FC),
                    borderRadius: BorderRadius.circular(14),
                    border: Border.all(color: const Color(0xFFDCE5ED)),
                  ),
                  child: Text(
                    'How this works: Changing your weekly limit recalculates budget progress for all displayed weeks based on your saved diary entries. In-app warnings appear at 80% used and when spending reaches or exceeds 100% of your limit.',
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: const Color(0xFF5B6C7B),
                    ),
                  ),
                ),
              ],
            ),
    );
  }
}

class _UnsetBudgetCard extends StatelessWidget {
  const _UnsetBudgetCard({
    required this.spentSen,
    required this.weekRange,
    required this.onSetBudget,
  });

  final int spentSen;
  final String weekRange;
  final VoidCallback onSetBudget;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFFDCE5ED)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(20),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            const Icon(
              Icons.account_balance_wallet_outlined,
              size: 44,
              color: Color(0xFF173D57),
            ),
            const SizedBox(height: 12),
            Text(
              'No weekly budget set yet',
              textAlign: TextAlign.center,
              style: theme.textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.w700,
                color: const Color(0xFF173D57),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Recorded spending for $weekRange is ${formatMyr(spentSen)}. Set a personal weekly limit to track your remaining allowance.',
              textAlign: TextAlign.center,
              style: theme.textTheme.bodyMedium?.copyWith(
                color: const Color(0xFF5B6C7B),
              ),
            ),
            const SizedBox(height: 18),
            FilledButton.icon(
              onPressed: onSetBudget,
              style: FilledButton.styleFrom(
                backgroundColor: const Color(0xFF173D57),
                padding: const EdgeInsets.symmetric(vertical: 14),
              ),
              icon: const Icon(Icons.add_rounded),
              label: const Text('Set Weekly Budget'),
            ),
          ],
        ),
      ),
    );
  }
}

class _ActiveBudgetCard extends StatelessWidget {
  const _ActiveBudgetCard({
    required this.status,
    required this.weekRange,
    required this.onEditBudget,
    required this.onClearBudget,
  });

  final BudgetStatus status;
  final String weekRange;
  final VoidCallback onEditBudget;
  final VoidCallback onClearBudget;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    final Color accentColor;
    final Color badgeBg;
    final String badgeLabel;

    switch (status.alertLevel) {
      case BudgetAlertLevel.overLimit:
        accentColor = const Color(0xFFB42318);
        badgeBg = const Color(0xFFFEE4E2);
        badgeLabel = 'Over budget';
      case BudgetAlertLevel.atLimit:
        accentColor = const Color(0xFFB42318);
        badgeBg = const Color(0xFFFEE4E2);
        badgeLabel = 'Limit reached';
      case BudgetAlertLevel.warning80:
        accentColor = const Color(0xFF93370D);
        badgeBg = const Color(0xFFFEF0C7);
        badgeLabel = '80%+ warning';
      case BudgetAlertLevel.normal:
      case BudgetAlertLevel.unset:
        accentColor = const Color(0xFF067647);
        badgeBg = const Color(0xFFDCFAE6);
        badgeLabel = 'Within budget';
    }

    return Card(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFFDCE5ED)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Weekly limit: ${formatMyr(status.limitSen!)}',
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFF173D57),
                  ),
                ),
                Container(
                  padding: const EdgeInsets.symmetric(
                    horizontal: 10,
                    vertical: 4,
                  ),
                  decoration: BoxDecoration(
                    color: badgeBg,
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: Text(
                    badgeLabel,
                    style: theme.textTheme.labelMedium?.copyWith(
                      fontWeight: FontWeight.w700,
                      color: accentColor,
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 8),
            Text(
              'Recorded for $weekRange: ${formatMyr(status.spentSen)}',
              style: theme.textTheme.bodyMedium?.copyWith(
                color: const Color(0xFF202A34),
              ),
            ),
            const SizedBox(height: 14),
            ClipRRect(
              borderRadius: BorderRadius.circular(8),
              child: LinearProgressIndicator(
                value: status.usedRatio.clamp(0.0, 1.0),
                minHeight: 16,
                backgroundColor: const Color(0xFFEAF0F5),
                valueColor: AlwaysStoppedAnimation<Color>(accentColor),
              ),
            ),
            const SizedBox(height: 14),
            Text(
              status.headline,
              style: theme.textTheme.headlineSmall?.copyWith(
                fontWeight: FontWeight.w800,
                color: accentColor,
              ),
            ),
            const SizedBox(height: 6),
            Text(
              status.detailText,
              style: theme.textTheme.bodyMedium?.copyWith(
                color: const Color(0xFF202A34),
              ),
            ),
            const SizedBox(height: 18),
            Row(
              children: [
                Expanded(
                  child: FilledButton.icon(
                    onPressed: onEditBudget,
                    style: FilledButton.styleFrom(
                      backgroundColor: const Color(0xFF173D57),
                      padding: const EdgeInsets.symmetric(vertical: 14),
                    ),
                    icon: const Icon(Icons.edit_rounded),
                    label: const Text('Edit Weekly Budget'),
                  ),
                ),
                const SizedBox(width: 10),
                OutlinedButton(
                  onPressed: onClearBudget,
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 14,
                      vertical: 14,
                    ),
                  ),
                  child: const Text('Clear'),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
