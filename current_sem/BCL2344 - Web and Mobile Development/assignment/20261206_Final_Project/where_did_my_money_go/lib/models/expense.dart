import 'package:flutter/material.dart';

enum ExpenseCategory {
  foodAndDrinks(
    storageKey: 'food_and_drinks',
    label: 'Food and Drinks',
    icon: Icons.restaurant_rounded,
    color: Color(0xFF173D57),
  ),
  transport(
    storageKey: 'transport',
    label: 'Transport',
    icon: Icons.directions_bus_rounded,
    color: Color(0xFF2B6CB0),
  ),
  shopping(
    storageKey: 'shopping',
    label: 'Shopping',
    icon: Icons.shopping_bag_rounded,
    color: Color(0xFF0F766E),
  ),
  bills(
    storageKey: 'bills',
    label: 'Bills',
    icon: Icons.receipt_long_rounded,
    color: Color(0xFFB45309),
  ),
  other(
    storageKey: 'other',
    label: 'Other',
    icon: Icons.category_rounded,
    color: Color(0xFF5B6C7B),
  );

  const ExpenseCategory({
    required this.storageKey,
    required this.label,
    required this.icon,
    required this.color,
  });

  final String storageKey;
  final String label;
  final IconData icon;
  final Color color;

  static ExpenseCategory fromStorageKey(String key) {
    return ExpenseCategory.values.firstWhere(
      (c) => c.storageKey == key,
      orElse: () => ExpenseCategory.other,
    );
  }
}

class Expense {
  const Expense({
    this.id,
    required this.amountSen,
    required this.category,
    required this.date,
    this.note,
    this.receiptPath,
    required this.createdAt,
  });

  final int? id;
  final int amountSen;
  final ExpenseCategory category;
  final DateTime date;
  final String? note;
  final String? receiptPath;
  final DateTime createdAt;

  bool get hasReceipt => receiptPath != null && receiptPath!.trim().isNotEmpty;

  Expense copyWith({
    int? id,
    int? amountSen,
    ExpenseCategory? category,
    DateTime? date,
    String? note,
    bool clearNote = false,
    String? receiptPath,
    bool clearReceiptPath = false,
    DateTime? createdAt,
  }) {
    return Expense(
      id: id ?? this.id,
      amountSen: amountSen ?? this.amountSen,
      category: category ?? this.category,
      date: date ?? this.date,
      note: clearNote ? null : (note ?? this.note),
      receiptPath: clearReceiptPath ? null : (receiptPath ?? this.receiptPath),
      createdAt: createdAt ?? this.createdAt,
    );
  }

  Map<String, Object?> toMap() {
    final normalizedDate = DateTime(date.year, date.month, date.day);
    final yyyy = normalizedDate.year.toString().padLeft(4, '0');
    final mm = normalizedDate.month.toString().padLeft(2, '0');
    final dd = normalizedDate.day.toString().padLeft(2, '0');
    return {
      if (id != null) 'id': id,
      'amount_sen': amountSen,
      'category': category.storageKey,
      'date': '$yyyy-$mm-$dd',
      'note': (note != null && note!.trim().isNotEmpty) ? note!.trim() : null,
      'receipt_path': (receiptPath != null && receiptPath!.trim().isNotEmpty)
          ? receiptPath!.trim()
          : null,
      'created_at': createdAt.toIso8601String(),
    };
  }

  factory Expense.fromMap(Map<String, Object?> map) {
    final dateParts = (map['date'] as String).split('-');
    final parsedDate = DateTime(
      int.parse(dateParts[0]),
      int.parse(dateParts[1]),
      int.parse(dateParts[2]),
    );
    return Expense(
      id: map['id'] as int?,
      amountSen: map['amount_sen'] as int,
      category: ExpenseCategory.fromStorageKey(map['category'] as String),
      date: parsedDate,
      note: map['note'] as String?,
      receiptPath: map['receipt_path'] as String?,
      createdAt: DateTime.parse(map['created_at'] as String),
    );
  }
}
