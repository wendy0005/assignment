import 'package:flutter/material.dart';

import '../utils/week_utils.dart';

class WeekSelectorBar extends StatelessWidget {
  const WeekSelectorBar({
    super.key,
    required this.weekStart,
    required this.onPrevious,
    required this.onNext,
    required this.canGoNext,
    this.onResetToCurrentWeek,
  });

  final DateTime weekStart;
  final VoidCallback onPrevious;
  final VoidCallback onNext;
  final bool canGoNext;
  final VoidCallback? onResetToCurrentWeek;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isCurrentWeek =
        isSameLocalDate(weekStart, mondayOfWeek(DateTime.now()));

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
      decoration: BoxDecoration(
        color: const Color(0xFFF7F9FC),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: const Color(0xFFDCE5ED)),
      ),
      child: Row(
        children: [
          IconButton(
            onPressed: onPrevious,
            tooltip: 'Previous week',
            icon: const Icon(Icons.chevron_left_rounded),
          ),
          Expanded(
            child: InkWell(
              onTap: isCurrentWeek ? null : onResetToCurrentWeek,
              borderRadius: BorderRadius.circular(8),
              child: Padding(
                padding: const EdgeInsets.symmetric(vertical: 4),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text(
                      formatWeekRange(weekStart),
                      textAlign: TextAlign.center,
                      style: theme.textTheme.titleSmall?.copyWith(
                        fontWeight: FontWeight.w700,
                        color: const Color(0xFF173D57),
                      ),
                    ),
                    Text(
                      isCurrentWeek ? 'This week (Mon–Sun)' : 'Tap for this week',
                      style: theme.textTheme.bodySmall?.copyWith(
                        color: const Color(0xFF5B6C7B),
                      ),
                    ),
                  ],
                ),
              ),
            ),
          ),
          IconButton(
            onPressed: canGoNext ? onNext : null,
            tooltip: 'Next week',
            icon: const Icon(Icons.chevron_right_rounded),
          ),
        ],
      ),
    );
  }
}
