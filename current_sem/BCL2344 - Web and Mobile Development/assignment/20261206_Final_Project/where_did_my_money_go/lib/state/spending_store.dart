import 'package:flutter/foundation.dart';

import '../data/database_helper.dart';
import '../models/expense.dart';
import '../services/spending_calculator.dart';
import '../utils/week_utils.dart';

class SpendingStore extends ChangeNotifier {
  SpendingStore({
    DatabaseHelper? databaseHelper,
    DateTime? initialWeek,
  })  : _db = databaseHelper ?? DatabaseHelper(),
        _selectedWeekStart = mondayOfWeek(initialWeek ?? DateTime.now());

  final DatabaseHelper _db;

  DateTime _selectedWeekStart;
  ExpenseCategory? _selectedCategoryFilter;
  List<Expense> _allExpenses = const [];
  int? _weeklyBudgetSen;
  bool _isLoading = true;
  int _activeTabIndex = 0;

  DateTime get selectedWeekStart => _selectedWeekStart;
  ExpenseCategory? get selectedCategoryFilter => _selectedCategoryFilter;
  List<Expense> get allExpenses => _allExpenses;
  int? get weeklyBudgetSen => _weeklyBudgetSen;
  bool get isLoading => _isLoading;
  int get activeTabIndex => _activeTabIndex;

  List<Expense> get weekExpenses =>
      SpendingCalculator.expensesForWeek(_allExpenses, _selectedWeekStart);

  List<Expense> get filteredWeekExpenses {
    final entries = weekExpenses;
    if (_selectedCategoryFilter == null) return entries;
    return entries
        .where((e) => e.category == _selectedCategoryFilter)
        .toList();
  }

  WeeklySummaryData get weeklySummary =>
      SpendingCalculator.buildWeeklySummary(_allExpenses, _selectedWeekStart);

  BudgetStatus get budgetStatus => SpendingCalculator.evaluateBudget(
        limitSen: _weeklyBudgetSen,
        spentSen: weeklySummary.totalSen,
      );

  Future<void> load() async {
    _isLoading = true;
    notifyListeners();

    _allExpenses = await _db.getAllExpenses();
    _weeklyBudgetSen = await _db.getWeeklyBudgetSen();

    _isLoading = false;
    notifyListeners();
  }

  void setActiveTab(int index) {
    if (_activeTabIndex == index) return;
    _activeTabIndex = index;
    notifyListeners();
  }

  void openDiaryForCategory(ExpenseCategory? category) {
    _selectedCategoryFilter = category;
    _activeTabIndex = 0;
    notifyListeners();
  }

  void selectWeek(DateTime date) {
    _selectedWeekStart = mondayOfWeek(date);
    notifyListeners();
  }

  void previousWeek() {
    _selectedWeekStart = _selectedWeekStart.subtract(const Duration(days: 7));
    notifyListeners();
  }

  void nextWeek() {
    final currentMonday = mondayOfWeek(DateTime.now());
    final candidate = _selectedWeekStart.add(const Duration(days: 7));
    if (!candidate.isAfter(currentMonday)) {
      _selectedWeekStart = candidate;
      notifyListeners();
    }
  }

  bool get canGoNextWeek {
    final currentMonday = mondayOfWeek(DateTime.now());
    return _selectedWeekStart.isBefore(currentMonday);
  }

  void setCategoryFilter(ExpenseCategory? category) {
    _selectedCategoryFilter = category;
    notifyListeners();
  }

  Future<void> addExpense({
    required int amountSen,
    required ExpenseCategory category,
    required DateTime date,
    String? note,
    String? receiptPath,
  }) async {
    final expense = Expense(
      amountSen: amountSen,
      category: category,
      date: normalizeLocalDate(date),
      note: note,
      receiptPath: receiptPath,
      createdAt: DateTime.now(),
    );
    await _db.insertExpense(expense);
    _selectedWeekStart = mondayOfWeek(date);
    await _reloadDataOnly();
  }

  Future<void> updateExpense(Expense updated) async {
    await _db.updateExpense(updated);
    _selectedWeekStart = mondayOfWeek(updated.date);
    await _reloadDataOnly();
  }

  Future<void> deleteExpense(int id) async {
    await _db.deleteExpense(id);
    await _reloadDataOnly();
  }

  Future<void> setWeeklyBudget(int sen) async {
    await _db.setWeeklyBudgetSen(sen);
    await _reloadDataOnly();
  }

  Future<void> clearWeeklyBudget() async {
    await _db.clearWeeklyBudget();
    await _reloadDataOnly();
  }

  Future<void> loadSampleData() async {
    await _db.seedSampleData();
    _selectedWeekStart = mondayOfWeek(DateTime.now());
    _selectedCategoryFilter = null;
    await _reloadDataOnly();
  }

  Future<void> _reloadDataOnly() async {
    _allExpenses = await _db.getAllExpenses();
    _weeklyBudgetSen = await _db.getWeeklyBudgetSen();
    notifyListeners();
  }
}
