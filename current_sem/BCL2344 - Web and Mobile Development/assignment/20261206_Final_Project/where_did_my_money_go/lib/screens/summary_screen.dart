import 'package:flutter/material.dart';

import '../services/export_service.dart';
import '../services/spending_calculator.dart';
import '../state/spending_store.dart';
import '../utils/currency_format.dart';
import '../widgets/week_selector_bar.dart';

class SummaryScreen extends StatelessWidget {
  const SummaryScreen({super.key, required this.store});

  final SpendingStore store;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final summary = store.weeklySummary;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Weekly Summary'),
        actions: [
          IconButton(
            tooltip: 'Export week as CSV',
            onPressed: store.weekExpenses.isEmpty
                ? null
                : () => ExportService.shareExpensesCsv(
                      store.weekExpenses,
                      label: 'week',
                    ),
            icon: const Icon(Icons.ios_share_rounded),
          ),
        ],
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
                const SizedBox(height: 12),
                if (summary.isEmpty)
                  _EmptySummaryCard(
                    onAddTap: () => store.setActiveTab(0),
                  )
                else ...[
                  _SummaryTotalCard(summary: summary),
                  const SizedBox(height: 14),
                  _CategoryBreakdownCard(
                    summary: summary,
                    onCategoryTap: (category) =>
                        store.openDiaryForCategory(category),
                  ),
                  const SizedBox(height: 14),
                  _WeekComparisonCard(summary: summary),
                  const SizedBox(height: 14),
                  if (summary.insights.isNotEmpty) ...[
                    Text(
                      'Friendly Spending Insights',
                      style: theme.textTheme.titleMedium?.copyWith(
                        fontWeight: FontWeight.w700,
                        color: const Color(0xFF173D57),
                      ),
                    ),
                    const SizedBox(height: 8),
                    ...summary.insights.map(
                      (insight) => Padding(
                        padding: const EdgeInsets.only(bottom: 10),
                        child: _InsightCard(
                          insight: insight,
                          onInspectDiary: () => store.openDiaryForCategory(
                            insight.linkedCategory,
                          ),
                        ),
                      ),
                    ),
                  ],
                ],
              ],
            ),
    );
  }
}

class _EmptySummaryCard extends StatelessWidget {
  const _EmptySummaryCard({required this.onAddTap});

  final VoidCallback onAddTap;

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
            Icons.bar_chart_rounded,
            size: 46,
            color: Color(0xFF5B6C7B),
          ),
          const SizedBox(height: 12),
          Text(
            'No recorded spending for this week',
            textAlign: TextAlign.center,
            style: theme.textTheme.titleMedium?.copyWith(
              fontWeight: FontWeight.w700,
              color: const Color(0xFF173D57),
            ),
          ),
          const SizedBox(height: 8),
          Text(
            'There are no diary entries for this Monday–Sunday period yet. This does not assume zero spending; add entries in the Diary tab to generate category totals and insights.',
            textAlign: TextAlign.center,
            style: theme.textTheme.bodyMedium?.copyWith(
              color: const Color(0xFF5B6C7B),
            ),
          ),
          const SizedBox(height: 16),
          OutlinedButton.icon(
            onPressed: onAddTap,
            icon: const Icon(Icons.menu_book_rounded),
            label: const Text('Go to Diary'),
          ),
        ],
      ),
    );
  }
}

class _SummaryTotalCard extends StatelessWidget {
  const _SummaryTotalCard({required this.summary});

  final WeeklySummaryData summary;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: const Color(0xFF173D57),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: [
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Total Recorded Spending',
                style: theme.textTheme.bodySmall?.copyWith(
                  color: const Color(0xFFDCE5ED),
                ),
              ),
              const SizedBox(height: 4),
              Text(
                formatMyr(summary.totalSen),
                style: theme.textTheme.headlineMedium?.copyWith(
                  color: Colors.white,
                  fontWeight: FontWeight.w800,
                ),
              ),
            ],
          ),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
            decoration: BoxDecoration(
              color: Colors.white.withValues(alpha: 0.14),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(
              summary.entryCount == 1
                  ? '1 entry'
                  : '${summary.entryCount} entries',
              style: theme.textTheme.bodySmall?.copyWith(
                color: Colors.white,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _CategoryBreakdownCard extends StatelessWidget {
  const _CategoryBreakdownCard({
    required this.summary,
    required this.onCategoryTap,
  });

  final WeeklySummaryData summary;
  final void Function(dynamic category) onCategoryTap;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final maxAmount = summary.categorySummaries.fold<int>(
      1,
      (max, item) => item.amountSen > max ? item.amountSen : max,
    );

    return Card(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFFDCE5ED)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Category Breakdown',
                  style: theme.textTheme.titleMedium?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFF173D57),
                  ),
                ),
                Text(
                  'Tap a row to inspect',
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF5B6C7B),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            ...summary.categorySummaries.map((item) {
              final ratio = item.amountSen / maxAmount;
              final pctText = '${item.sharePercent.round()}%';
              return InkWell(
                onTap: item.entryCount > 0
                    ? () => onCategoryTap(item.category)
                    : null,
                borderRadius: BorderRadius.circular(10),
                child: Padding(
                  padding: const EdgeInsets.symmetric(vertical: 8),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        children: [
                          Icon(
                            item.category.icon,
                            size: 18,
                            color: item.category.color,
                          ),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Text(
                              item.category.label,
                              style: theme.textTheme.bodyMedium?.copyWith(
                                fontWeight: FontWeight.w600,
                                color: const Color(0xFF202A34),
                              ),
                            ),
                          ),
                          Text(
                            '${formatMyr(item.amountSen)} ($pctText)',
                            style: theme.textTheme.bodyMedium?.copyWith(
                              fontWeight: FontWeight.w700,
                              color: const Color(0xFF173D57),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 6),
                      ClipRRect(
                        borderRadius: BorderRadius.circular(6),
                        child: LinearProgressIndicator(
                          value: item.amountSen == 0 ? 0 : ratio.clamp(0.03, 1.0),
                          minHeight: 10,
                          backgroundColor: const Color(0xFFEAF0F5),
                          valueColor: AlwaysStoppedAnimation<Color>(
                            item.category.color,
                          ),
                        ),
                      ),
                    ],
                  ),
                ),
              );
            }),
          ],
        ),
      ),
    );
  }
}

class _WeekComparisonCard extends StatelessWidget {
  const _WeekComparisonCard({required this.summary});

  final WeeklySummaryData summary;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final hasBaseline = summary.previousWeekHasEntries &&
        summary.previousWeekTotalSen > 0;

    String comparisonHeadline;
    Color headlineColor = const Color(0xFF173D57);

    if (!hasBaseline) {
      comparisonHeadline = 'No recorded baseline from the preceding week';
      headlineColor = const Color(0xFF5B6C7B);
    } else if (summary.absoluteChangeSen < 0) {
      final absDiff = formatMyr(summary.absoluteChangeSen.abs());
      final pct = summary.percentageChange!.abs().toStringAsFixed(1);
      comparisonHeadline = '$absDiff less recorded ($pct% lower)';
      headlineColor = const Color(0xFF067647);
    } else if (summary.absoluteChangeSen > 0) {
      final absDiff = formatMyr(summary.absoluteChangeSen);
      final pct = summary.percentageChange!.toStringAsFixed(1);
      comparisonHeadline = '$absDiff more recorded ($pct% higher)';
      headlineColor = const Color(0xFFB45309);
    } else {
      comparisonHeadline = 'Same total as the preceding week';
    }

    return Card(
      elevation: 0,
      color: const Color(0xFFF7F9FC),
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFFDCE5ED)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              'Week-to-Week Comparison',
              style: theme.textTheme.titleMedium?.copyWith(
                fontWeight: FontWeight.w700,
                color: const Color(0xFF173D57),
              ),
            ),
            const SizedBox(height: 8),
            Text(
              hasBaseline
                  ? 'Previous week total: ${formatMyr(summary.previousWeekTotalSen)}'
                  : 'Previous week total: No entries recorded',
              style: theme.textTheme.bodyMedium?.copyWith(
                color: const Color(0xFF202A34),
              ),
            ),
            const SizedBox(height: 4),
            Text(
              comparisonHeadline,
              style: theme.textTheme.titleSmall?.copyWith(
                fontWeight: FontWeight.w700,
                color: headlineColor,
              ),
            ),
            const SizedBox(height: 8),
            Text(
              'Note: Entering fewer purchases lowers your recorded total and does not necessarily reflect a change in actual spending.',
              style: theme.textTheme.bodySmall?.copyWith(
                color: const Color(0xFF5B6C7B),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _InsightCard extends StatelessWidget {
  const _InsightCard({
    required this.insight,
    required this.onInspectDiary,
  });

  final SpendingInsight insight;
  final VoidCallback onInspectDiary;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(
      elevation: 0,
      color: Colors.white,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14),
        side: const BorderSide(color: Color(0xFFDCE5ED)),
      ),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const Icon(
                  Icons.lightbulb_outline_rounded,
                  size: 18,
                  color: Color(0xFF173D57),
                ),
                const SizedBox(width: 6),
                Expanded(
                  child: Text(
                    insight.title,
                    style: theme.textTheme.labelLarge?.copyWith(
                      fontWeight: FontWeight.w700,
                      color: const Color(0xFF173D57),
                    ),
                  ),
                ),
              ],
            ),
            const SizedBox(height: 6),
            Text(
              insight.message,
              style: theme.textTheme.bodyMedium?.copyWith(
                color: const Color(0xFF202A34),
              ),
            ),
            const SizedBox(height: 8),
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  insight.periodLabel,
                  style: theme.textTheme.bodySmall?.copyWith(
                    color: const Color(0xFF5B6C7B),
                  ),
                ),
                TextButton(
                  onPressed: onInspectDiary,
                  style: TextButton.styleFrom(
                    padding: const EdgeInsets.symmetric(horizontal: 8),
                    minimumSize: Size.zero,
                    tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                  ),
                  child: Text(
                    insight.linkedCategory != null
                        ? 'View ${insight.linkedCategory!.label}'
                        : 'Open Diary',
                  ),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}
