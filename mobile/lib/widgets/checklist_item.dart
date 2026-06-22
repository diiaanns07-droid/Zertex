import 'package:flutter/material.dart';
import '../models/equipment.dart';
import '../theme/app_theme.dart';

class ChecklistItemWidget extends StatelessWidget {
  final ChecklistItem item;
  final bool checked;
  final ValueChanged<bool?> onChanged;

  const ChecklistItemWidget({
    super.key,
    required this.item,
    required this.checked,
    required this.onChanged,
  });

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final isCritical = item.critical;

    return AnimatedContainer(
      duration: const Duration(milliseconds: 200),
      margin: const EdgeInsets.only(bottom: 8),
      decoration: BoxDecoration(
        color: checked
            ? c.green.withValues(alpha: 0.07)
            : isCritical
                ? c.red.withValues(alpha: 0.05)
                : c.surface,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(
          color: checked
              ? c.green.withValues(alpha: 0.30)
              : isCritical
                  ? c.red.withValues(alpha: 0.25)
                  : c.border,
        ),
        boxShadow: checked
            ? []
            : [
                BoxShadow(
                  color: Colors.black.withValues(alpha: 0.03),
                  blurRadius: 4,
                  offset: const Offset(0, 1),
                ),
              ],
      ),
      child: CheckboxListTile(
        value: checked,
        onChanged: onChanged,
        contentPadding: const EdgeInsets.symmetric(horizontal: 12, vertical: 4),
        controlAffinity: ListTileControlAffinity.leading,
        checkboxShape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(6)),
        activeColor: c.green,
        checkColor: Colors.white,
        title: Text(
          item.step,
          style: TextStyle(
            fontSize: 13,
            height: 1.4,
            color: checked ? c.t3 : c.t1,
          ),
        ),
        secondary: isCritical && !checked
            ? Tooltip(
                message: 'Критический шаг',
                child: Icon(Icons.warning_amber_rounded, color: c.red, size: 18),
              )
            : null,
      ),
    );
  }
}
