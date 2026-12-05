import 'package:flutter/material.dart';

import '../models/expense.dart';
import '../services/export_service.dart';
import '../services/spending_calculator.dart';
import '../state/spending_store.dart';
import '../utils/currency_format.dart';
import '../utils/week_utils.dart';
import '../widgets/week_selector_bar.dart';
import 'expense_form_screen.dart';

class DiaryScreen extends StatelessWidget {
  const DiaryScreen({super.key, required this.store});

  final SpendingStore store;

  Future<void> _openExpenseForm(
    BuildContext context, {
    Expense? existing,
  }) async {
    final message = await Navigator.of(context).push<String>(
      MaterialPageRoute(
        builder: (_) => ExpenseFormScreen(
          store: store,
          existingExpense: existing,
        ),
      ),
    );
    if (message != null && context.mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(message),
          behavior: SnackBarBehavior.floating,
        ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final entries = store.filteredWeekExpenses;
    final weekTotal = store.weeklySummary.totalSen;
    final budget = store.budgetStatus;

    final grouped = <DateTime, List<Expense>>{};
    for (final entry in entries) {
      final day = normalizeLocalDate(entry.date);
      grouped.putIfAbsent(day, () => []).add(entry);
    }
    final sortedDays = grouped.keys.toList()..sort((a, b) => b.compareTo(a));

    return Scaffold(
      appBar: AppBar(
        title: const Text('Spending Diary'),
        actions: [
          PopupMenuButton<String>(
            tooltip: 'Options',
            onSelected: (value) async {
              if (value == 'export_all') {
                if (store.allExpenses.isEmpty) {
                  if (context.mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('No expenses recorded to export yet.'),
                        behavior: SnackBarBehavior.floating,
                      ),
                    );
                  }
                  return;
                }
                await ExportService.shareExpensesCsv(
                  store.allExpenses,
                  label: 'all',
                );
              } else if (value == 'export_week') {
                if (store.weekExpenses.isEmpty) {
                  if (context.mounted) {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('No expenses in this week to export.'),
                        behavior: SnackBarBehavior.floating,
                      ),
                    );
                  }
                  return;
                }
                await ExportService.shareExpensesCsv(
                  store.weekExpenses,
                  label: 'week',
                );
              } else if (value == 'sample') {
                await store.loadSampleData();
                if (context.mounted) {
                  ScaffoldMessenger.of(context).showSnackBar(
                    const SnackBar(
                      content: Text('Loaded sample student week (RM160.00).'),
                      behavior: SnackBarBehavior.floating,
                    ),
                  );
                }
              }
            },
            itemBuilder: (context) => const [
              PopupMenuItem(
                value: 'export_all',
                child: ListTile(
                  dense: true,
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(Icons.ios_share_rounded, size: 20),
                  title: Text('Export all data (CSV)'),
                ),
              ),
              PopupMenuItem(
                value: 'export_week',
                child: ListTile(
                  dense: true,
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(Icons.calendar_view_week_rounded, size: 20),
                  title: Text('Export this week (CSV)'),
                ),
              ),
              PopupMenuDivider(),
              PopupMenuItem(
                value: 'sample',
                child: ListTile(
                  dense: true,
                  contentPadding: EdgeInsets.zero,
                  leading: Icon(Icons.science_outlined, size: 20),
                  title: Text('Load sample week data'),
                ),
              ),
            ],
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => _openExpenseForm(context),
        backgroundColor: const Color(0xFF173D57),
        foregroundColor: Colors.white,
        icon: const Icon(Icons.add_rounded),
        label: const Text(
          'Add Expense',
          style: TextStyle(fontWeight: FontWeight.w700),
        ),
      ),
      body: store.isLoading
          ? const Center(child: CircularProgressIndicator())
          : ListView(
              padding: const EdgeInsets.fromLTRB(16, 12, 16, 96),
              children: [
                WeekSelectorBar(
                  weekStart: store.selectedWeekStart,
                  onPrevious: store.previousWeek,
                  onNext: store.nextWeek,
                  canGoNext: store.canGoNextWeek,
                  onResetToCurrentWeek: () => store.selectWeek(DateTime.now()),
                ),
                const SizedBox(height: 12),
                _DiaryHeaderCard(
                  weekTotalSen: weekTotal,
                  entryCount: store.weekExpenses.length,
                  budget: budget,
                  onTapBudget: () => store.setActiveTab(2),
                ),
                const SizedBox(height: 12),
                SingleChildScrollView(
                  scrollDirection: Axis.horizontal,
                  child: Row(
                    children: [
                      FilterChip(
                        label: const Text('All'),
                        selected: store.selectedCategoryFilter == null,
                        onSelected: (_) => store.setCategoryFilter(null),
                      ),
                      const SizedBox(width: 8),
                      ...ExpenseCategory.values.map((category) {
                        final isSelected =
                            store.selectedCategoryFilter == category;
                        return Padding(
                          padding: const EdgeInsets.only(right: 8),
                          child: FilterChip(
                            avatar: Icon(
                              category.icon,
                              size: 16,
                              color: isSelected ? Colors.white : category.color,
                            ),
                            label: Text(category.label),
                            selected: isSelected,
                            onSelected: (_) {
                              store.setCategoryFilter(
                                isSelected ? null : category,
                              );
                            },
                          ),
                        );
                      }),
                    ],
                  ),
                ),
                const SizedBox(height: 12),
                if (entries.isEmpty)
                  _EmptyDiaryCard(
                    hasFilter: store.selectedCategoryFilter != null,
                    filterLabel: store.selectedCategoryFilter?.label,
                    onClearFilter: () => store.setCategoryFilter(null),
                    onAddExpense: () => _openExpenseForm(context),
                  )
                else
                  ...sortedDays.map((day) {
                    final dayEntries = grouped[day]!;
                    final dayTotal = dayEntries.fold<int>(
                      0,
                      (sum, e) => sum + e.amountSen,
                    );
                    return Padding(
                      padding: const EdgeInsets.only(bottom: 14),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.stretch,
                        children: [
                          Padding(
                            padding: const EdgeInsets.symmetric(
                              horizontal: 4,
                              vertical: 6,
                            ),
                            child: Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Text(
                                  formatDayHeader(day),
                                  style: theme.textTheme.titleSmall?.copyWith(
                                    fontWeight: FontWeight.w700,
                                    color: const Color(0xFF173D57),
                                  ),
                                ),
                                Text(
                                  formatMyr(dayTotal),
                                  style: theme.textTheme.titleSmall?.copyWith(
                                    fontWeight: FontWeight.w700,
                                    color: const Color(0xFF202A34),
                                  ),
                                ),
                              ],
                            ),
                          ),
                          Card(
                            elevation: 0,
                            color: Colors.white,
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(14),
                              side: const BorderSide(color: Color(0xFFDCE5ED)),
                            ),
                            child: Column(
                              children: [
                                for (int i = 0; i < dayEntries.length; i++) ...[
                                  if (i > 0)
                                    const Divider(
                                      height: 1,
                                      indent: 64,
                                      color: Color(0xFFEAF0F5),
                                    ),
                                  _ExpenseRow(
                                    expense: dayEntries[i],
                                    onTap: () => _openExpenseForm(
                                      context,
                                      existing: dayEntries[i],
                                    ),
                                  ),
                                ],
                              ],
                            ),
                          ),
                        ],
                      ),
                    );
                  }),
              ],
            ),
    );
  }
}

class _DiaryHeaderCard extends StatelessWidget {
  const _DiaryHeaderCard({
    required this.weekTotalSen,
    required this.entryCount,
    required this.budget,
    required this.onTapBudget,
  });

  final int weekTotalSen;
  final int entryCount;
  final BudgetStatus budget;
  final VoidCallback onTapBudget;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final showAlert = budget.alertLevel == BudgetAlertLevel.warning80 ||
        budget.alertLevel == BudgetAlertLevel.atLimit ||
        budget.alertLevel == BudgetAlertLevel.overLimit;

    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFF173D57),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Recorded spending this week',
            style: theme.textTheme.bodySmall?.copyWith(
              color: const Color(0xFFDCE5ED),
            ),
          ),
          const SizedBox(height: 4),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            crossAxisAlignment: CrossAxisAlignment.end,
            children: [
              Text(
                formatMyr(weekTotalSen),
                style: theme.textTheme.headlineMedium?.copyWith(
                  color: Colors.white,
                  fontWeight: FontWeight.w800,
                ),
              ),
              Text(
                entryCount == 1 ? '1 entry' : '$entryCount entries',
                style: theme.textTheme.bodyMedium?.copyWith(
                  color: const Color(0xFFDCE5ED),
                ),
              ),
            ],
          ),
          if (showAlert) ...[
            const SizedBox(height: 12),
            InkWell(
              onTap: onTapBudget,
              borderRadius: BorderRadius.circular(10),
              child: Container(
                padding: const EdgeInsets.symmetric(
                  horizontal: 10,
                  vertical: 8,
                ),
                decoration: BoxDecoration(
                  color: budget.alertLevel == BudgetAlertLevel.overLimit
                      ? const Color(0xFFFEE4E2)
                      : const Color(0xFFFEF0C7),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Row(
                  children: [
                    Icon(
                      Icons.warning_amber_rounded,
                      size: 18,
                      color: budget.alertLevel == BudgetAlertLevel.overLimit
                          ? const Color(0xFFB42318)
                          : const Color(0xFF93370D),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        'Budget alert: ${budget.headline}',
                        style: theme.textTheme.bodySmall?.copyWith(
                          fontWeight: FontWeight.w700,
                          color: budget.alertLevel == BudgetAlertLevel.overLimit
                              ? const Color(0xFFB42318)
                              : const Color(0xFF93370D),
                        ),
                      ),
                    ),
                    const Icon(Icons.chevron_right_rounded, size: 18),
                  ],
                ),
              ),
            ),
          ],
        ],
      ),
    );
  }
}

class _ExpenseRow extends StatelessWidget {
  const _ExpenseRow({
    required this.expense,
    required this.onTap,
  });

  final Expense expense;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final hasNote = expense.note != null && expense.note!.trim().isNotEmpty;

    return ListTile(
      onTap: onTap,
      contentPadding: const EdgeInsets.symmetric(horizontal: 14, vertical: 4),
      leading: CircleAvatar(
        backgroundColor: expense.category.color.withValues(alpha: 0.12),
        child: Icon(
          expense.category.icon,
          color: expense.category.color,
          size: 20,
        ),
      ),
      title: Text(
        hasNote ? expense.note! : expense.category.label,
        maxLines: 1,
        overflow: TextOverflow.ellipsis,
        style: theme.textTheme.bodyLarge?.copyWith(
          fontWeight: FontWeight.w600,
          color: const Color(0xFF202A34),
        ),
      ),
      subtitle: (hasNote || expense.hasReceipt)
          ? Row(
              children: [
                if (hasNote)
                  Text(
                    expense.category.label,
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: const Color(0xFF5B6C7B),
                    ),
                  ),
                if (hasNote && expense.hasReceipt) const SizedBox(width: 6),
                if (expense.hasReceipt)
                  const Icon(
                    Icons.receipt_rounded,
                    size: 14,
                    color: Color(0xFF173D57),
                  ),
              ],
            )
          : null,
      trailing: Text(
        formatMyr(expense.amountSen),
        style: theme.textTheme.titleMedium?.copyWith(
          fontWeight: FontWeight.w700,
          color: const Color(0xFF173D57),
        ),
      ),
    );
  }
}

class _EmptyDiaryCard extends StatelessWidget {
  const _EmptyDiaryCard({
    required this.hasFilter,
    this.filterLabel,
    required this.onClearFilter,
    required this.onAddExpense,
  });

  final bool hasFilter;
  final String? filterLabel;
  final VoidCallback onClearFilter;
  final VoidCallback onAddExpense;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Container(
      padding: const EdgeInsets.all(24),
      decoration: BoxDecoration(
        color: const Color(0xFFF7F9FC),
        borderRadius: BorderRadius.circular(16),
        border: Border.all(color: const Color(0xFFDCE5ED)),
      ),
      child: Column(
        children: [
          const Icon(
            Icons.menu_book_rounded,
            size: 44,
            color: Color(0xFF5B6C7B),
          ),
          const SizedBox(height: 12),
          Text(
            hasFilter
                ? 'No $filterLabel entries this week'
                : 'No expenses recorded for this week',
            textAlign: TextAlign.center,
            style: theme.textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w700,
              color: const Color(0xFF173D57),
            ),
          ),
          const SizedBox(height: 6),
          Text(
            hasFilter
                ? 'Try clearing the category filter or switching weeks.'
                : 'Tap Add Expense below to log a purchase in Malaysian ringgit.',
            textAlign: TextAlign.center,
            style: theme.textTheme.bodyMedium?.copyWith(
              color: const Color(0xFF5B6C7B),
            ),
          ),
          const SizedBox(height: 16),
          if (hasFilter)
            OutlinedButton(
              onPressed: onClearFilter,
              child: const Text('Show all categories'),
            )
          else
            FilledButton.icon(
              onPressed: onAddExpense,
              style: FilledButton.styleFrom(
                backgroundColor: const Color(0xFF173D57),
              ),
              icon: const Icon(Icons.add_rounded),
              label: const Text('Add Expense'),
            ),
        ],
      ),
    );
  }
}
