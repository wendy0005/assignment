import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import '../models/expense.dart';
import '../utils/week_utils.dart';

class DatabaseHelper {
  DatabaseHelper({this.customPath});

  static const _dbName = 'where_did_my_money_go.db';
  static const _dbVersion = 2;
  static const _weeklyBudgetKey = 'weekly_budget_sen';

  final String? customPath;
  Database? _db;

  Future<Database> get database async {
    if (_db != null && _db!.isOpen) {
      return _db!;
    }
    _db = await _open();
    return _db!;
  }

  Future<Database> _open() async {
    final path = customPath ?? p.join(await getDatabasesPath(), _dbName);
    return openDatabase(
      path,
      version: _dbVersion,
      onCreate: (db, version) async {
        await db.execute('''
          CREATE TABLE expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount_sen INTEGER NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT,
            receipt_path TEXT,
            created_at TEXT NOT NULL
          )
        ''');
        await db.execute('''
          CREATE INDEX idx_expenses_date ON expenses(date)
        ''');
        await db.execute('''
          CREATE TABLE settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
          )
        ''');
      },
      onUpgrade: (db, oldVersion, newVersion) async {
        if (oldVersion < 2) {
          await db.execute('ALTER TABLE expenses ADD COLUMN receipt_path TEXT');
        }
      },
    );
  }

  Future<void> close() async {
    if (_db != null && _db!.isOpen) {
      await _db!.close();
      _db = null;
    }
  }

  Future<Expense> insertExpense(Expense expense) async {
    final db = await database;
    final id = await db.insert('expenses', expense.toMap());
    return expense.copyWith(id: id);
  }

  Future<List<Expense>> getAllExpenses() async {
    final db = await database;
    final rows = await db.query(
      'expenses',
      orderBy: 'date DESC, created_at DESC',
    );
    return rows.map(Expense.fromMap).toList();
  }

  Future<int> updateExpense(Expense expense) async {
    if (expense.id == null) {
      throw ArgumentError('Cannot update an expense without an id.');
    }
    final db = await database;
    return db.update(
      'expenses',
      expense.toMap(),
      where: 'id = ?',
      whereArgs: [expense.id],
    );
  }

  Future<int> deleteExpense(int id) async {
    final db = await database;
    return db.delete(
      'expenses',
      where: 'id = ?',
      whereArgs: [id],
    );
  }

  Future<int?> getWeeklyBudgetSen() async {
    final db = await database;
    final rows = await db.query(
      'settings',
      where: 'key = ?',
      whereArgs: [_weeklyBudgetKey],
      limit: 1,
    );
    if (rows.isEmpty) return null;
    return int.tryParse(rows.first['value'] as String);
  }

  Future<void> setWeeklyBudgetSen(int sen) async {
    if (sen <= 0) {
      throw ArgumentError('Weekly budget must be positive.');
    }
    final db = await database;
    await db.insert(
      'settings',
      {'key': _weeklyBudgetKey, 'value': sen.toString()},
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
  }

  Future<void> clearWeeklyBudget() async {
    final db = await database;
    await db.delete(
      'settings',
      where: 'key = ?',
      whereArgs: [_weeklyBudgetKey],
    );
  }

  Future<void> seedSampleData({DateTime? referenceDate}) async {
    final db = await database;
    final today = normalizeLocalDate(referenceDate ?? DateTime.now());
    final thisMonday = mondayOfWeek(today);
    final lastMonday = thisMonday.subtract(const Duration(days: 7));

    DateTime clampToToday(DateTime candidate) {
      return candidate.isAfter(today) ? today : candidate;
    }

    final samples = <Expense>[
      // Current week: RM160.00 total against RM200.00 budget (80% used)
      Expense(
        amountSen: 1200,
        category: ExpenseCategory.foodAndDrinks,
        date: clampToToday(thisMonday.add(const Duration(days: 2))),
        note: 'Lunch at campus',
        createdAt: DateTime.now(),
      ),
      Expense(
        amountSen: 1850,
        category: ExpenseCategory.foodAndDrinks,
        date: clampToToday(thisMonday.add(const Duration(days: 1))),
        note: 'Nasi lemak & iced teh tarik',
        createdAt: DateTime.now().subtract(const Duration(hours: 2)),
      ),
      Expense(
        amountSen: 1950,
        category: ExpenseCategory.foodAndDrinks,
        date: thisMonday,
        note: 'Dinner with coursemates',
        createdAt: DateTime.now().subtract(const Duration(hours: 5)),
      ),
      Expense(
        amountSen: 1400,
        category: ExpenseCategory.foodAndDrinks,
        date: thisMonday,
        note: 'Morning coffee & pastry',
        createdAt: DateTime.now().subtract(const Duration(hours: 9)),
      ),
      Expense(
        amountSen: 2600,
        category: ExpenseCategory.transport,
        date: clampToToday(thisMonday.add(const Duration(days: 1))),
        note: 'MRT pass top-up',
        createdAt: DateTime.now().subtract(const Duration(hours: 3)),
      ),
      Expense(
        amountSen: 3500,
        category: ExpenseCategory.shopping,
        date: thisMonday,
        note: 'Notebook & stationery',
        createdAt: DateTime.now().subtract(const Duration(hours: 6)),
      ),
      Expense(
        amountSen: 2500,
        category: ExpenseCategory.bills,
        date: thisMonday,
        note: 'Prepaid mobile data plan',
        createdAt: DateTime.now().subtract(const Duration(hours: 8)),
      ),
      Expense(
        amountSen: 1000,
        category: ExpenseCategory.other,
        date: clampToToday(thisMonday.add(const Duration(days: 2))),
        note: 'Assignment printing',
        createdAt: DateTime.now().subtract(const Duration(minutes: 30)),
      ),
      // Previous week: RM180.00 total
      Expense(
        amountSen: 5400,
        category: ExpenseCategory.foodAndDrinks,
        date: lastMonday.add(const Duration(days: 1)),
        note: 'Weekly campus lunches',
        createdAt: DateTime.now().subtract(const Duration(days: 8)),
      ),
      Expense(
        amountSen: 3200,
        category: ExpenseCategory.transport,
        date: lastMonday.add(const Duration(days: 2)),
        note: 'Grab & LRT rides',
        createdAt: DateTime.now().subtract(const Duration(days: 7)),
      ),
      Expense(
        amountSen: 6400,
        category: ExpenseCategory.shopping,
        date: lastMonday.add(const Duration(days: 4)),
        note: 'USB-C hub',
        createdAt: DateTime.now().subtract(const Duration(days: 5)),
      ),
      Expense(
        amountSen: 3000,
        category: ExpenseCategory.bills,
        date: lastMonday,
        note: 'Cloud storage & print credit',
        createdAt: DateTime.now().subtract(const Duration(days: 9)),
      ),
    ];

    await db.transaction((txn) async {
      await txn.delete('expenses');
      for (final item in samples) {
        await txn.insert('expenses', item.toMap());
      }
      await txn.insert(
        'settings',
        {'key': _weeklyBudgetKey, 'value': '20000'},
        conflictAlgorithm: ConflictAlgorithm.replace,
      );
    });
  }
}
