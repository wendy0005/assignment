String formatMyr(int sen, {bool showPlus = false}) {
  final isNegative = sen < 0;
  final absSen = sen.abs();
  final ringgit = absSen ~/ 100;
  final remainderSen = absSen % 100;
  final formatted = 'RM$ringgit.${remainderSen.toString().padLeft(2, '0')}';
  if (isNegative) return '-$formatted';
  if (showPlus && sen > 0) return '+$formatted';
  return formatted;
}

class AmountValidationResult {
  const AmountValidationResult({this.amountSen, this.error});

  final int? amountSen;
  final String? error;

  bool get isValid => amountSen != null && error == null;
}

AmountValidationResult validateAndParseMyr(String rawInput) {
  final trimmed = rawInput.trim();
  if (trimmed.isEmpty) {
    return const AmountValidationResult(error: 'Please enter an amount.');
  }

  final validPattern = RegExp(r'^\d+(\.\d{1,2})?$');
  if (!validPattern.hasMatch(trimmed)) {
    return const AmountValidationResult(
      error: 'Enter a valid amount with at most 2 decimal places (e.g. 12.50).',
    );
  }

  final parts = trimmed.split('.');
  final ringgit = int.parse(parts[0]);
  final senPart = parts.length == 2 ? parts[1].padRight(2, '0') : '00';
  final totalSen = ringgit * 100 + int.parse(senPart);

  if (totalSen <= 0) {
    return const AmountValidationResult(
      error: 'Amount must be greater than RM0.00.',
    );
  }

  if (totalSen > 100000000) {
    return const AmountValidationResult(
      error: 'Amount is too large for a single diary entry.',
    );
  }

  return AmountValidationResult(amountSen: totalSen);
}
