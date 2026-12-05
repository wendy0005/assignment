import 'package:intl/intl.dart';

DateTime normalizeLocalDate(DateTime date) {
  return DateTime(date.year, date.month, date.day);
}

DateTime mondayOfWeek(DateTime date) {
  final local = normalizeLocalDate(date);
  return local.subtract(Duration(days: local.weekday - DateTime.monday));
}

DateTime sundayOfWeek(DateTime date) {
  return mondayOfWeek(date).add(const Duration(days: 6));
}

bool isDateInWeek(DateTime date, DateTime weekMonday) {
  final d = normalizeLocalDate(date);
  final start = mondayOfWeek(weekMonday);
  final end = start.add(const Duration(days: 6));
  return !d.isBefore(start) && !d.isAfter(end);
}

bool isSameLocalDate(DateTime a, DateTime b) {
  return a.year == b.year && a.month == b.month && a.day == b.day;
}

bool isFutureLocalDate(DateTime date, {DateTime? now}) {
  final today = normalizeLocalDate(now ?? DateTime.now());
  final target = normalizeLocalDate(date);
  return target.isAfter(today);
}

String formatWeekRange(DateTime weekMonday) {
  final start = mondayOfWeek(weekMonday);
  final end = start.add(const Duration(days: 6));
  if (start.year == end.year && start.month == end.month) {
    final monthYear = DateFormat('MMMM yyyy').format(end);
    return '${start.day}–${end.day} $monthYear';
  }
  if (start.year == end.year) {
    final startStr = DateFormat('d MMM').format(start);
    final endStr = DateFormat('d MMM yyyy').format(end);
    return '$startStr – $endStr';
  }
  final startStr = DateFormat('d MMM yyyy').format(start);
  final endStr = DateFormat('d MMM yyyy').format(end);
  return '$startStr – $endStr';
}

String formatDayHeader(DateTime date, {DateTime? now}) {
  final today = normalizeLocalDate(now ?? DateTime.now());
  final target = normalizeLocalDate(date);
  if (isSameLocalDate(target, today)) {
    return 'Today, ${DateFormat('d MMM').format(target)}';
  }
  if (isSameLocalDate(target, today.subtract(const Duration(days: 1)))) {
    return 'Yesterday, ${DateFormat('d MMM').format(target)}';
  }
  return DateFormat('EEE, d MMM yyyy').format(target);
}
