import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:sqflite_common_ffi/sqflite_ffi.dart';

import 'package:where_did_my_money_go/data/database_helper.dart';
import 'package:where_did_my_money_go/main.dart';
import 'package:where_did_my_money_go/models/expense.dart';
import 'package:where_did_my_money_go/services/export_service.dart';
import 'package:where_did_my_money_go/services/spending_calculator.dart';
import 'package:where_did_my_money_go/state/spending_store.dart';
import 'package:where_did_my_money_go/utils/currency_format.dart';
import 'package:where_did_my_money_go/utils/week_utils.dart';

void main() {
  sqfliteFfiInit();
  databaseFactory = databaseFactoryFfi;

  group('Validation & Formatting', () {
    test('rejects empty, zero, negative, and >2 decimal amounts', () {
      expect(validateAndParseMyr('').isValid, isFalse);
      expect(validateAndParseMyr('0').isValid, isFalse);
      expect(validateAndParseMyr('0.00').isValid, isFalse);
      expect(validateAndParseMyr('-5.00').isValid, isFalse);
      expect(validateAndParseMyr('12.345').isValid, isFalse);
      expect(validateAndParseMyr('abc').isValid, isFalse);
    });

    test('parses valid MYR amounts into whole-number sen', () {
      expect(validateAndParseMyr('12').amountSen, 1200);
      expect(validateAndParseMyr('12.5').amountSen, 1250);
      expect(validateAndParseMyr('12.50').amountSen, 1250);
      expect(formatMyr(16000), 'RM160.00');
      expect(formatMyr(50), 'RM0.50');
    });

    test('detects future dates and Monday-to-Sunday week boundaries', () {
      final wednesday = DateTime(2026, 10, 21);
      final monday = mondayOfWeek(wednesday);
      final sunday = sundayOfWeek(wednesday);
      expect(monday, DateTime(2026, 10, 19));
      expect(sunday, DateTime(2026, 10, 25));
      expect(isDateInWeek(monday, monday), isTrue);
      expect(isDateInWeek(sunday, monday), isTrue);
      expect(isDateInWeek(DateTime(2026, 10, 18), monday), isFalse);
      expect(isDateInWeek(DateTime(2026, 10, 26), monday), isFalse);

      final now = DateTime(2026, 12, 2);
      expect(isFutureLocalDate(DateTime(2026, 12, 3), now: now), isTrue);
      expect(isFutureLocalDate(DateTime(2026, 12, 2), now: now), isFalse);
    });
  });

  group('SQLite CRUD & Recalculation', () {
    test('inserts, reads, updates, and deletes expenses and budget', () async {
      final db = DatabaseHelper(customPath: inMemoryDatabasePath);
      final inserted = await db.insertExpense(
        Expense(
          amountSen: 1200,
          category: ExpenseCategory.foodAndDrinks,
          date: DateTime(2026, 10, 22),
          note: 'Lunch at campus',
          createdAt: DateTime(2026, 10, 22, 12, 30),
        ),
      );
      expect(inserted.id, isNotNull);

      var all = await db.getAllExpenses();
      expect(all.length, 1);
      expect(all.first.amountSen, 1200);
      expect(all.first.note, 'Lunch at campus');

      await db.updateExpense(inserted.copyWith(amountSen: 1000));
      all = await db.getAllExpenses();
      expect(all.first.amountSen, 1000);

      await db.setWeeklyBudgetSen(20000);
      expect(await db.getWeeklyBudgetSen(), 20000);

      await db.deleteExpense(inserted.id!);
      all = await db.getAllExpenses();
      expect(all, isEmpty);
      await db.close();
    });

    test('persists receiptPath and formats CSV export cleanly', () async {
      final db = DatabaseHelper(customPath: inMemoryDatabasePath);
      final inserted = await db.insertExpense(
        Expense(
          amountSen: 1550,
          category: ExpenseCategory.foodAndDrinks,
          date: DateTime(2026, 12, 2),
          note: 'Lunch, "special" set',
          receiptPath: '/tmp/receipt_1.jpg',
          createdAt: DateTime(2026, 12, 2, 13, 0),
        ),
      );
      final all = await db.getAllExpenses();
      expect(all.first.receiptPath, '/tmp/receipt_1.jpg');
      expect(all.first.hasReceipt, isTrue);

      final csv = ExportService.buildExpensesCsv([inserted]);
      expect(csv, contains('Date,Category,Amount (MYR),Note,Has Receipt'));
      expect(csv, contains('2026-12-02,Food and Drinks,15.50,"Lunch, ""special"" set",Yes'));
      await db.close();
    });
  });

  group('Weekly Summary & Budget Warnings', () {
    test('handles empty week, zero baseline, 80% warning, exact limit, and over budget', () {
      final weekStart = DateTime(2026, 10, 19);
      final emptySummary = SpendingCalculator.buildWeeklySummary([], weekStart);
      expect(emptySummary.isEmpty, isTrue);
      expect(emptySummary.previousWeekHasEntries, isFalse);
      expect(emptySummary.percentageChange, isNull);

      final unsetBudget = SpendingCalculator.evaluateBudget(
        limitSen: null,
        spentSen: 16000,
      );
      expect(unsetBudget.alertLevel, BudgetAlertLevel.unset);

      final warn80 = SpendingCalculator.evaluateBudget(
        limitSen: 20000,
        spentSen: 16000,
      );
      expect(warn80.alertLevel, BudgetAlertLevel.warning80);
      expect(warn80.usedPercent, 80);
      expect(warn80.remainingSen, 4000);

      final atLimit = SpendingCalculator.evaluateBudget(
        limitSen: 20000,
        spentSen: 20000,
      );
      expect(atLimit.alertLevel, BudgetAlertLevel.atLimit);

      final overLimit = SpendingCalculator.evaluateBudget(
        limitSen: 20000,
        spentSen: 21000,
      );
      expect(overLimit.alertLevel, BudgetAlertLevel.overLimit);
      expect(overLimit.headline, 'RM10.00 over budget');
    });

    test('computes category breakdown and week-to-week comparison accurately', () {
      final weekStart = DateTime(2026, 10, 19);
      final prevWeekDay = DateTime(2026, 10, 14);
      final entries = [
        Expense(
          amountSen: 6400,
          category: ExpenseCategory.foodAndDrinks,
          date: DateTime(2026, 10, 19),
          createdAt: DateTime(2026, 10, 19, 9),
        ),
        Expense(
          amountSen: 9600,
          category: ExpenseCategory.shopping,
          date: DateTime(2026, 10, 25),
          createdAt: DateTime(2026, 10, 25, 18),
        ),
        Expense(
          amountSen: 18000,
          category: ExpenseCategory.bills,
          date: prevWeekDay,
          createdAt: DateTime(2026, 10, 14, 10),
        ),
      ];

      final summary = SpendingCalculator.buildWeeklySummary(entries, weekStart);
      expect(summary.totalSen, 16000);
      expect(summary.previousWeekHasEntries, isTrue);
      expect(summary.previousWeekTotalSen, 18000);
      expect(summary.absoluteChangeSen, -2000);
      expect(summary.percentageChange, closeTo(-11.11, 0.1));
      expect(summary.insights.length, 3);
    });
  });

  group('Widget Integration', () {
    testWidgets('renders Diary, Summary, and Budget tabs with seeded data', (tester) async {
      late DatabaseHelper db;
      late SpendingStore store;
      await tester.runAsync(() async {
        db = DatabaseHelper(customPath: inMemoryDatabasePath);
        await db.seedSampleData();
        store = SpendingStore(databaseHelper: db);
        await store.load();
      });

      await tester.pumpWidget(WhereDidMyMoneyGoApp(store: store));
      await tester.pumpAndSettle();

      expect(find.text('Spending Diary'), findsOneWidget);
      expect(find.text('RM160.00'), findsOneWidget);
      expect(find.textContaining('80% used'), findsOneWidget);

      await tester.tap(find.text('Summary'));
      await tester.pumpAndSettle();
      expect(find.text('Weekly Summary'), findsOneWidget);
      expect(find.text('Category Breakdown'), findsOneWidget);
      await tester.scrollUntilVisible(
        find.text('Week-to-Week Comparison'),
        200,
        scrollable: find.byType(Scrollable).last,
      );
      expect(find.text('Week-to-Week Comparison'), findsOneWidget);

      await tester.tap(find.text('Budget'));
      await tester.pumpAndSettle();
      expect(find.text('Weekly Budget'), findsOneWidget);
      expect(find.text('80% used'), findsOneWidget);

      await tester.runAsync(() async {
        await db.close();
      });
    });
  });
}
