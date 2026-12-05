import 'dart:io';

import 'package:intl/intl.dart';
import 'package:path/path.dart' as p;
import 'package:share_plus/share_plus.dart';

import '../models/expense.dart';

class ExportService {
  static String escapeCsvField(String value) {
    final needsQuotes =
        value.contains(',') || value.contains('"') || value.contains('\n');
    if (!needsQuotes) return value;
    return '"${value.replaceAll('"', '""')}"';
  }

  static String buildExpensesCsv(List<Expense> expenses) {
    final buffer = StringBuffer();
    buffer.writeln('Date,Category,Amount (MYR),Note,Has Receipt');

    final sorted = [...expenses]
      ..sort((a, b) {
        final dateCmp = b.date.compareTo(a.date);
        if (dateCmp != 0) return dateCmp;
        return b.createdAt.compareTo(a.createdAt);
      });

    for (final e in sorted) {
      final dateStr = DateFormat('yyyy-MM-dd').format(e.date);
      final amountStr =
          '${e.amountSen ~/ 100}.${(e.amountSen % 100).toString().padLeft(2, '0')}';
      final noteStr = e.note?.trim() ?? '';
      final receiptStr = e.hasReceipt ? 'Yes' : 'No';
      buffer.writeln([
        escapeCsvField(dateStr),
        escapeCsvField(e.category.label),
        escapeCsvField(amountStr),
        escapeCsvField(noteStr),
        receiptStr,
      ].join(','));
    }

    return buffer.toString();
  }

  static Future<void> shareExpensesCsv(
    List<Expense> expenses, {
    String label = 'all',
  }) async {
    final csvContent = buildExpensesCsv(expenses);
    final dir = Directory.systemTemp;
    final stamp = DateFormat('yyyyMMdd_HHmm').format(DateTime.now());
    final fileName = 'where_did_my_money_go_${label}_$stamp.csv';
    final file = File(p.join(dir.path, fileName));
    await file.writeAsString(csvContent);

    await SharePlus.instance.share(
      ShareParams(
        files: [XFile(file.path, mimeType: 'text/csv')],
        subject: 'Where Did My Money Go? Expense Export ($label)',
        text: 'Exported ${expenses.length} recorded expenses from Where Did My Money Go?',
      ),
    );
  }
}
