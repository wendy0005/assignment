import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:intl/intl.dart';
import 'package:path/path.dart' as p;
import 'package:sqflite/sqflite.dart';

import '../models/expense.dart';
import '../state/spending_store.dart';
import '../utils/currency_format.dart';
import '../utils/week_utils.dart';

class ExpenseFormScreen extends StatefulWidget {
  const ExpenseFormScreen({
    super.key,
    required this.store,
    this.existingExpense,
  });

  final SpendingStore store;
  final Expense? existingExpense;

  bool get isEditing => existingExpense != null;

  @override
  State<ExpenseFormScreen> createState() => _ExpenseFormScreenState();
}

class _ExpenseFormScreenState extends State<ExpenseFormScreen> {
  final _formKey = GlobalKey<FormState>();
  final _picker = ImagePicker();
  late final TextEditingController _amountController;
  late final TextEditingController _noteController;

  ExpenseCategory? _selectedCategory;
  late DateTime _selectedDate;
  String? _receiptPath;
  String? _categoryError;
  String? _dateError;
  bool _isSaving = false;

  @override
  void initState() {
    super.initState();
    final existing = widget.existingExpense;
    if (existing != null) {
      final ringgit = existing.amountSen ~/ 100;
      final sen = (existing.amountSen % 100).toString().padLeft(2, '0');
      _amountController = TextEditingController(text: '$ringgit.$sen');
      _noteController = TextEditingController(text: existing.note ?? '');
      _selectedCategory = existing.category;
      _selectedDate = existing.date;
      _receiptPath = existing.receiptPath;
    } else {
      _amountController = TextEditingController();
      _noteController = TextEditingController();
      _selectedCategory = null;
      _selectedDate = normalizeLocalDate(DateTime.now());
      _receiptPath = null;
    }
  }

  @override
  void dispose() {
    _amountController.dispose();
    _noteController.dispose();
    super.dispose();
  }

  Future<void> _pickReceipt(ImageSource source) async {
    try {
      final picked = await _picker.pickImage(
        source: source,
        maxWidth: 1600,
        imageQuality: 85,
      );
      if (picked == null) return;

      final dbDir = await getDatabasesPath();
      final receiptsDir = Directory(p.join(dbDir, 'receipts'));
      if (!await receiptsDir.exists()) {
        await receiptsDir.create(recursive: true);
      }

      final ext = p.extension(picked.path).isNotEmpty
          ? p.extension(picked.path)
          : '.jpg';
      final savedPath = p.join(
        receiptsDir.path,
        'receipt_${DateTime.now().millisecondsSinceEpoch}$ext',
      );
      await File(picked.path).copy(savedPath);

      if (mounted) {
        setState(() => _receiptPath = savedPath);
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Could not attach receipt photo: $e'),
            behavior: SnackBarBehavior.floating,
          ),
        );
      }
    }
  }

  void _previewReceipt() {
    if (_receiptPath == null || !File(_receiptPath!).existsSync()) return;
    showDialog<void>(
      context: context,
      builder: (context) => Dialog(
        insetPadding: const EdgeInsets.all(16),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            AppBar(
              title: const Text('Receipt Photo'),
              automaticallyImplyLeading: false,
              actions: [
                IconButton(
                  onPressed: () => Navigator.of(context).pop(),
                  icon: const Icon(Icons.close_rounded),
                ),
              ],
            ),
            Flexible(
              child: InteractiveViewer(
                child: Image.file(
                  File(_receiptPath!),
                  fit: BoxFit.contain,
                ),
              ),
            ),
          ],
        ),
      ),
    );
  }

  Future<void> _pickDate() async {
    final today = normalizeLocalDate(DateTime.now());
    final picked = await showDatePicker(
      context: context,
      initialDate: _selectedDate.isAfter(today) ? today : _selectedDate,
      firstDate: DateTime(2020, 1, 1),
      lastDate: today,
      helpText: 'Select expense date',
    );
    if (picked != null) {
      setState(() {
        _selectedDate = normalizeLocalDate(picked);
        _dateError = null;
      });
    }
  }

  Future<void> _save() async {
    final formValid = _formKey.currentState?.validate() ?? false;
    final categoryMissing = _selectedCategory == null;
    final dateInFuture = isFutureLocalDate(_selectedDate);

    setState(() {
      _categoryError = categoryMissing ? 'Please select a category.' : null;
      _dateError = dateInFuture ? 'Date cannot be in the future.' : null;
    });

    if (!formValid || categoryMissing || dateInFuture) {
      return;
    }

    final parsed = validateAndParseMyr(_amountController.text);
    if (!parsed.isValid || parsed.amountSen == null) return;

    setState(() => _isSaving = true);
    try {
      if (widget.isEditing) {
        final updated = widget.existingExpense!.copyWith(
          amountSen: parsed.amountSen!,
          category: _selectedCategory!,
          date: _selectedDate,
          note: _noteController.text,
          clearNote: _noteController.text.trim().isEmpty,
          receiptPath: _receiptPath,
          clearReceiptPath: _receiptPath == null,
        );
        await widget.store.updateExpense(updated);
        if (mounted) {
          Navigator.of(context)
              .pop('Expense updated (${formatMyr(parsed.amountSen!)})');
        }
      } else {
        await widget.store.addExpense(
          amountSen: parsed.amountSen!,
          category: _selectedCategory!,
          date: _selectedDate,
          note: _noteController.text,
          receiptPath: _receiptPath,
        );
        if (mounted) {
          Navigator.of(context)
              .pop('Expense saved (${formatMyr(parsed.amountSen!)})');
        }
      }
    } finally {
      if (mounted) {
        setState(() => _isSaving = false);
      }
    }
  }

  Future<void> _confirmAndDelete() async {
    final existing = widget.existingExpense;
    if (existing?.id == null) return;

    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Delete expense?'),
        content: Text(
          'Remove ${formatMyr(existing!.amountSen)} (${existing.category.label}) from your diary? Weekly totals and budget indicators will recalculate.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.of(context).pop(false),
            child: const Text('Cancel'),
          ),
          FilledButton(
            style: FilledButton.styleFrom(
              backgroundColor: const Color(0xFFB42318),
            ),
            onPressed: () => Navigator.of(context).pop(true),
            child: const Text('Delete'),
          ),
        ],
      ),
    );

    if (confirmed == true) {
      setState(() => _isSaving = true);
      await widget.store.deleteExpense(existing!.id!);
      if (mounted) {
        Navigator.of(context).pop('Expense deleted');
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final hasReceiptFile =
        _receiptPath != null && File(_receiptPath!).existsSync();

    return Scaffold(
      appBar: AppBar(
        title: Text(widget.isEditing ? 'Edit Expense' : 'Add Expense'),
        actions: [
          if (widget.isEditing)
            IconButton(
              onPressed: _isSaving ? null : _confirmAndDelete,
              tooltip: 'Delete expense',
              icon: const Icon(Icons.delete_outline_rounded),
            ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(16),
          child: Form(
            key: _formKey,
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  'Amount (MYR)',
                  style: theme.textTheme.labelLarge?.copyWith(
                    color: const Color(0xFF173D57),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: _amountController,
                  keyboardType: const TextInputType.numberWithOptions(
                    decimal: true,
                  ),
                  textInputAction: TextInputAction.next,
                  style: theme.textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.w700,
                    color: const Color(0xFF173D57),
                  ),
                  decoration: InputDecoration(
                    prefixText: 'RM ',
                    prefixStyle: theme.textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.w700,
                      color: const Color(0xFF5B6C7B),
                    ),
                    hintText: '0.00',
                    filled: true,
                    fillColor: const Color(0xFFF7F9FC),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                  validator: (value) {
                    return validateAndParseMyr(value ?? '').error;
                  },
                ),
                const SizedBox(height: 20),
                Text(
                  'Category',
                  style: theme.textTheme.labelLarge?.copyWith(
                    color: const Color(0xFF173D57),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: ExpenseCategory.values.map((category) {
                    final selected = _selectedCategory == category;
                    return ChoiceChip(
                      selected: selected,
                      onSelected: (_) {
                        setState(() {
                          _selectedCategory = category;
                          _categoryError = null;
                        });
                      },
                      avatar: Icon(
                        category.icon,
                        size: 18,
                        color: selected ? Colors.white : category.color,
                      ),
                      label: Text(category.label),
                      selectedColor: const Color(0xFF173D57),
                      labelStyle: TextStyle(
                        color:
                            selected ? Colors.white : const Color(0xFF202A34),
                        fontWeight:
                            selected ? FontWeight.w700 : FontWeight.w500,
                      ),
                    );
                  }).toList(),
                ),
                if (_categoryError != null) ...[
                  const SizedBox(height: 6),
                  Text(
                    _categoryError!,
                    style: theme.textTheme.bodySmall?.copyWith(
                      color: theme.colorScheme.error,
                    ),
                  ),
                ],
                const SizedBox(height: 20),
                Text(
                  'Date',
                  style: theme.textTheme.labelLarge?.copyWith(
                    color: const Color(0xFF173D57),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                InkWell(
                  onTap: _pickDate,
                  borderRadius: BorderRadius.circular(12),
                  child: InputDecorator(
                    decoration: InputDecoration(
                      prefixIcon: const Icon(Icons.calendar_today_rounded),
                      filled: true,
                      fillColor: const Color(0xFFF7F9FC),
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                      errorText: _dateError,
                    ),
                    child: Text(
                      DateFormat('EEEE, d MMMM yyyy').format(_selectedDate),
                      style: theme.textTheme.bodyLarge,
                    ),
                  ),
                ),
                const SizedBox(height: 20),
                Text(
                  'Note (optional)',
                  style: theme.textTheme.labelLarge?.copyWith(
                    color: const Color(0xFF173D57),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                TextFormField(
                  controller: _noteController,
                  maxLength: 80,
                  textCapitalization: TextCapitalization.sentences,
                  decoration: InputDecoration(
                    hintText: 'e.g. Lunch at campus',
                    filled: true,
                    fillColor: const Color(0xFFF7F9FC),
                    border: OutlineInputBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                ),
                const SizedBox(height: 12),
                Text(
                  'Receipt Photo (optional)',
                  style: theme.textTheme.labelLarge?.copyWith(
                    color: const Color(0xFF173D57),
                    fontWeight: FontWeight.w700,
                  ),
                ),
                const SizedBox(height: 8),
                if (hasReceiptFile)
                  Container(
                    padding: const EdgeInsets.all(10),
                    decoration: BoxDecoration(
                      color: const Color(0xFFF7F9FC),
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(color: const Color(0xFFDCE5ED)),
                    ),
                    child: Row(
                      children: [
                        InkWell(
                          onTap: _previewReceipt,
                          borderRadius: BorderRadius.circular(8),
                          child: ClipRRect(
                            borderRadius: BorderRadius.circular(8),
                            child: Image.file(
                              File(_receiptPath!),
                              width: 72,
                              height: 72,
                              fit: BoxFit.cover,
                            ),
                          ),
                        ),
                        const SizedBox(width: 12),
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                'Receipt attached',
                                style: theme.textTheme.bodyMedium?.copyWith(
                                  fontWeight: FontWeight.w700,
                                  color: const Color(0xFF173D57),
                                ),
                              ),
                              const SizedBox(height: 4),
                              Text(
                                'Tap thumbnail to view full size',
                                style: theme.textTheme.bodySmall?.copyWith(
                                  color: const Color(0xFF5B6C7B),
                                ),
                              ),
                            ],
                          ),
                        ),
                        IconButton(
                          tooltip: 'Remove receipt',
                          onPressed: () => setState(() => _receiptPath = null),
                          icon: const Icon(
                            Icons.close_rounded,
                            color: Color(0xFFB42318),
                          ),
                        ),
                      ],
                    ),
                  )
                else
                  Row(
                    children: [
                      Expanded(
                        child: OutlinedButton.icon(
                          onPressed: () => _pickReceipt(ImageSource.camera),
                          icon: const Icon(Icons.camera_alt_outlined),
                          label: const Text('Take Photo'),
                          style: OutlinedButton.styleFrom(
                            padding: const EdgeInsets.symmetric(vertical: 12),
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12),
                            ),
                          ),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Expanded(
                        child: OutlinedButton.icon(
                          onPressed: () => _pickReceipt(ImageSource.gallery),
                          icon: const Icon(Icons.photo_library_outlined),
                          label: const Text('Gallery'),
                          style: OutlinedButton.styleFrom(
                            padding: const EdgeInsets.symmetric(vertical: 12),
                            shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12),
                            ),
                          ),
                        ),
                      ),
                    ],
                  ),
                const SizedBox(height: 24),
                FilledButton.icon(
                  onPressed: _isSaving ? null : _save,
                  icon: const Icon(Icons.check_rounded),
                  label: Text(
                    widget.isEditing ? 'Update Expense' : 'Save Expense',
                    style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                    ),
                  ),
                  style: FilledButton.styleFrom(
                    backgroundColor: const Color(0xFF173D57),
                    padding: const EdgeInsets.symmetric(vertical: 16),
                    shape: RoundedRectangleBorder(
                      borderRadius: BorderRadius.circular(12),
                    ),
                  ),
                ),
                if (widget.isEditing) ...[
                  const SizedBox(height: 12),
                  OutlinedButton.icon(
                    onPressed: _isSaving ? null : _confirmAndDelete,
                    icon: const Icon(Icons.delete_outline_rounded),
                    label: const Text('Delete Entry'),
                    style: OutlinedButton.styleFrom(
                      foregroundColor: const Color(0xFFB42318),
                      side: const BorderSide(color: Color(0xFFFDA29B)),
                      padding: const EdgeInsets.symmetric(vertical: 14),
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(12),
                      ),
                    ),
                  ),
                ],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
