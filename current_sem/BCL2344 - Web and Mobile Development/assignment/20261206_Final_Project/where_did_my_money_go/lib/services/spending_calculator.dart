import '../models/expense.dart';
import '../utils/currency_format.dart';
import '../utils/week_utils.dart';

class CategorySummary {
  const CategorySummary({
    required this.category,
    required this.amountSen,
    required this.entryCount,
    required this.sharePercent,
  });

  final ExpenseCategory category;
  final int amountSen;
  final int entryCount;
  final double sharePercent;
}

class SpendingInsight {
  const SpendingInsight({
    required this.title,
    required this.message,
    required this.periodLabel,
    this.linkedCategory,
  });

  final String title;
  final String message;
  final String periodLabel;
  final ExpenseCategory? linkedCategory;
}

class WeeklySummaryData {
  const WeeklySummaryData({
    required this.weekStart,
    required this.weekEnd,
    required this.totalSen,
    required this.entryCount,
    required this.categorySummaries,
    required this.previousWeekTotalSen,
    required this.previousWeekHasEntries,
    required this.absoluteChangeSen,
    required this.percentageChange,
    required this.insights,
  });

  final DateTime weekStart;
  final DateTime weekEnd;
  final int totalSen;
  final int entryCount;
  final List<CategorySummary> categorySummaries;
  final int previousWeekTotalSen;
  final bool previousWeekHasEntries;
  final int absoluteChangeSen;
  final double? percentageChange;
  final List<SpendingInsight> insights;

  bool get isEmpty => entryCount == 0;
}

enum BudgetAlertLevel {
  unset,
  normal,
  warning80,
  atLimit,
  overLimit,
}

class BudgetStatus {
  const BudgetStatus({
    required this.limitSen,
    required this.spentSen,
    required this.remainingSen,
    required this.usedRatio,
    required this.usedPercent,
    required this.alertLevel,
    required this.headline,
    required this.detailText,
  });

  final int? limitSen;
  final int spentSen;
  final int remainingSen;
  final double usedRatio;
  final int usedPercent;
  final BudgetAlertLevel alertLevel;
  final String headline;
  final String detailText;
}

class SpendingCalculator {
  static List<Expense> expensesForWeek(
    List<Expense> allExpenses,
    DateTime weekStart,
  ) {
    final monday = mondayOfWeek(weekStart);
    return allExpenses
        .where((e) => isDateInWeek(e.date, monday))
        .toList()
      ..sort((a, b) {
        final dateCompare = b.date.compareTo(a.date);
        if (dateCompare != 0) return dateCompare;
        return b.createdAt.compareTo(a.createdAt);
      });
  }

  static WeeklySummaryData buildWeeklySummary(
    List<Expense> allExpenses,
    DateTime weekStart,
  ) {
    final monday = mondayOfWeek(weekStart);
    final sunday = sundayOfWeek(monday);
    final prevMonday = monday.subtract(const Duration(days: 7));
    final periodLabel = formatWeekRange(monday);

    final currentEntries = expensesForWeek(allExpenses, monday);
    final previousEntries = expensesForWeek(allExpenses, prevMonday);

    final totalSen = currentEntries.fold<int>(0, (sum, e) => sum + e.amountSen);
    final prevTotalSen = previousEntries.fold<int>(
      0,
      (sum, e) => sum + e.amountSen,
    );

    final Map<ExpenseCategory, int> amountByCategory = {
      for (final c in ExpenseCategory.values) c: 0,
    };
    final Map<ExpenseCategory, int> countByCategory = {
      for (final c in ExpenseCategory.values) c: 0,
    };

    for (final entry in currentEntries) {
      amountByCategory[entry.category] =
          (amountByCategory[entry.category] ?? 0) + entry.amountSen;
      countByCategory[entry.category] =
          (countByCategory[entry.category] ?? 0) + 1;
    }

    final summaries = ExpenseCategory.values.map((category) {
      final amount = amountByCategory[category] ?? 0;
      final count = countByCategory[category] ?? 0;
      final share = totalSen > 0 ? (amount / totalSen) * 100.0 : 0.0;
      return CategorySummary(
        category: category,
        amountSen: amount,
        entryCount: count,
        sharePercent: share,
      );
    }).toList()
      ..sort((a, b) => b.amountSen.compareTo(a.amountSen));

    final previousHasEntries = previousEntries.isNotEmpty;
    final absoluteChangeSen = totalSen - prevTotalSen;
    final double? percentageChange = (previousHasEntries && prevTotalSen > 0)
        ? ((totalSen - prevTotalSen) / prevTotalSen) * 100.0
        : null;

    final insights = _buildInsights(
      periodLabel: periodLabel,
      currentEntries: currentEntries,
      totalSen: totalSen,
      summaries: summaries,
      previousHasEntries: previousHasEntries,
      prevTotalSen: prevTotalSen,
      absoluteChangeSen: absoluteChangeSen,
      percentageChange: percentageChange,
    );

    return WeeklySummaryData(
      weekStart: monday,
      weekEnd: sunday,
      totalSen: totalSen,
      entryCount: currentEntries.length,
      categorySummaries: summaries,
      previousWeekTotalSen: prevTotalSen,
      previousWeekHasEntries: previousHasEntries,
      absoluteChangeSen: absoluteChangeSen,
      percentageChange: percentageChange,
      insights: insights,
    );
  }

  static List<SpendingInsight> _buildInsights({
    required String periodLabel,
    required List<Expense> currentEntries,
    required int totalSen,
    required List<CategorySummary> summaries,
    required bool previousHasEntries,
    required int prevTotalSen,
    required int absoluteChangeSen,
    required double? percentageChange,
  }) {
    if (currentEntries.isEmpty) {
      return const [];
    }

    final insights = <SpendingInsight>[];

    final nonEmpty = summaries.where((s) => s.amountSen > 0).toList();
    if (nonEmpty.isNotEmpty) {
      final topByAmount = nonEmpty.first;
      final roundedShare = topByAmount.sharePercent.round();
      final countLabel = topByAmount.entryCount == 1
          ? '1 entry'
          : '${topByAmount.entryCount} entries';
      insights.add(
        SpendingInsight(
          title: 'Largest Category Share',
          message:
              '${topByAmount.category.label} made up $roundedShare% of your recorded spending this week (${formatMyr(topByAmount.amountSen)} across $countLabel).',
          periodLabel: periodLabel,
          linkedCategory: topByAmount.category,
        ),
      );
    }

    final byFrequency = summaries.where((s) => s.entryCount > 0).toList()
      ..sort((a, b) {
        final countCmp = b.entryCount.compareTo(a.entryCount);
        if (countCmp != 0) return countCmp;
        return b.amountSen.compareTo(a.amountSen);
      });
    if (byFrequency.isNotEmpty) {
      final topFreq = byFrequency.first;
      final entryWord = topFreq.entryCount == 1 ? 'entry' : 'entries';
      insights.add(
        SpendingInsight(
          title: 'Most Frequent Category',
          message:
              'Your most frequent category was ${topFreq.category.label}: ${topFreq.entryCount} $entryWord recorded during $periodLabel.',
          periodLabel: periodLabel,
          linkedCategory: topFreq.category,
        ),
      );
    }

    if (previousHasEntries && prevTotalSen > 0 && percentageChange != null) {
      final absDiff = formatMyr(absoluteChangeSen.abs());
      final absPct = percentageChange.abs().toStringAsFixed(1);
      if (absoluteChangeSen < 0) {
        insights.add(
          SpendingInsight(
            title: 'Week-to-Week Shift',
            message:
                'Recorded spending is $absDiff lower ($absPct%) than the previous week. Fewer logged purchases can also reduce this total.',
            periodLabel: periodLabel,
          ),
        );
      } else if (absoluteChangeSen > 0) {
        insights.add(
          SpendingInsight(
            title: 'Week-to-Week Shift',
            message:
                'Recorded spending is $absDiff higher ($absPct%) than the previous week across your logged entries.',
            periodLabel: periodLabel,
          ),
        );
      } else {
        insights.add(
          SpendingInsight(
            title: 'Week-to-Week Shift',
            message:
                'Recorded spending matches the previous week at ${formatMyr(totalSen)}.',
            periodLabel: periodLabel,
          ),
        );
      }
    }

    return insights;
  }

  static BudgetStatus evaluateBudget({
    required int? limitSen,
    required int spentSen,
  }) {
    if (limitSen == null || limitSen <= 0) {
      return BudgetStatus(
        limitSen: null,
        spentSen: spentSen,
        remainingSen: 0,
        usedRatio: 0,
        usedPercent: 0,
        alertLevel: BudgetAlertLevel.unset,
        headline: 'No weekly budget set',
        detailText:
            'Set a weekly spending limit to track remaining allowance and receive in-app warnings.',
      );
    }

    final remainingSen = limitSen - spentSen;
    final usedRatio = spentSen / limitSen;
    final usedPercent = (usedRatio * 100).round();

    if (spentSen > limitSen) {
      final overAmount = formatMyr(spentSen - limitSen);
      return BudgetStatus(
        limitSen: limitSen,
        spentSen: spentSen,
        remainingSen: remainingSen,
        usedRatio: usedRatio,
        usedPercent: usedPercent,
        alertLevel: BudgetAlertLevel.overLimit,
        headline: '$overAmount over budget',
        detailText:
            'Recorded spending (${formatMyr(spentSen)}) has exceeded your ${formatMyr(limitSen)} weekly limit ($usedPercent% used).',
      );
    }

    if (spentSen == limitSen) {
      return BudgetStatus(
        limitSen: limitSen,
        spentSen: spentSen,
        remainingSen: 0,
        usedRatio: 1.0,
        usedPercent: 100,
        alertLevel: BudgetAlertLevel.atLimit,
        headline: '100% used — Limit reached',
        detailText:
            'You have reached your ${formatMyr(limitSen)} weekly limit with RM0.00 remaining.',
      );
    }

    if (usedRatio >= 0.8) {
      return BudgetStatus(
        limitSen: limitSen,
        spentSen: spentSen,
        remainingSen: remainingSen,
        usedRatio: usedRatio,
        usedPercent: usedPercent,
        alertLevel: BudgetAlertLevel.warning80,
        headline: '$usedPercent% used',
        detailText:
            '${formatMyr(remainingSen)} remaining out of your ${formatMyr(limitSen)} weekly limit.',
      );
    }

    return BudgetStatus(
      limitSen: limitSen,
      spentSen: spentSen,
      remainingSen: remainingSen,
      usedRatio: usedRatio,
      usedPercent: usedPercent,
      alertLevel: BudgetAlertLevel.normal,
      headline: '${formatMyr(remainingSen)} remaining',
      detailText:
          '$usedPercent% of your ${formatMyr(limitSen)} weekly limit used so far.',
    );
  }
}
