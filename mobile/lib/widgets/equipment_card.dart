import 'package:flutter/material.dart';
import '../models/equipment.dart';
import '../theme/app_theme.dart';

class EquipmentCard extends StatefulWidget {
  final Equipment equipment;
  final VoidCallback onTap;

  const EquipmentCard({super.key, required this.equipment, required this.onTap});

  @override
  State<EquipmentCard> createState() => _EquipmentCardState();
}

class _EquipmentCardState extends State<EquipmentCard> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final hasDoc = widget.equipment.hasFullDocs;

    return GestureDetector(
      onTap: widget.onTap,
      onTapDown: (_) => setState(() => _pressed = true),
      onTapUp: (_) => setState(() => _pressed = false),
      onTapCancel: () => setState(() => _pressed = false),
      child: AnimatedScale(
        scale: _pressed ? 0.98 : 1.0,
        duration: const Duration(milliseconds: 120),
        curve: Curves.easeOut,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 150),
          margin: const EdgeInsets.only(bottom: 8),
          padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 13),
          decoration: BoxDecoration(
            color: _pressed ? c.surface2 : c.surface,
            borderRadius: BorderRadius.circular(16),
            border: Border.all(color: c.border),
            boxShadow: [
              BoxShadow(
                color: Colors.black.withValues(alpha: 0.03),
                blurRadius: 6,
                offset: const Offset(0, 2),
              ),
            ],
          ),
          child: Row(
            children: [
              Stack(
                clipBehavior: Clip.none,
                children: [
                  Container(
                    width: 42, height: 42,
                    decoration: BoxDecoration(
                      color: hasDoc ? c.primary.withValues(alpha: 0.10) : c.surface2,
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: Icon(
                      _iconFor(widget.equipment.short),
                      color: hasDoc ? c.primary : c.t3,
                      size: 18,
                    ),
                  ),
                  Positioned(
                    right: -2, bottom: -2,
                    child: Container(
                      width: 10, height: 10,
                      decoration: BoxDecoration(
                        color: hasDoc ? c.green : c.t4,
                        shape: BoxShape.circle,
                        border: Border.all(color: c.surface, width: 1.5),
                      ),
                    ),
                  ),
                ],
              ),
              const SizedBox(width: 13),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      widget.equipment.short,
                      style: TextStyle(
                        color: c.t1, fontSize: 14,
                        fontWeight: FontWeight.w600, letterSpacing: -0.1,
                      ),
                    ),
                    const SizedBox(height: 2),
                    Text(
                      widget.equipment.name,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(color: c.t3, fontSize: 12),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 10),
              Container(
                padding: const EdgeInsets.symmetric(horizontal: 9, vertical: 4),
                decoration: BoxDecoration(
                  color: hasDoc ? c.green.withValues(alpha: 0.10) : c.surface2,
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text(
                  hasDoc ? 'Полная' : 'Базовая',
                  style: TextStyle(
                    fontSize: 10,
                    color: hasDoc ? c.green : c.t3,
                    fontWeight: FontWeight.w500,
                  ),
                ),
              ),
              const SizedBox(width: 6),
              Icon(Icons.chevron_right_rounded, color: c.t4, size: 17),
            ],
          ),
        ),
      ),
    );
  }

  IconData _iconFor(String short) {
    final s = short.toLowerCase();
    if (s.contains('печ') || s.contains('northglass'))  return Icons.local_fire_department_outlined;
    if (s.contains('мойк') || s.contains('hqx'))        return Icons.water_drop_outlined;
    if (s.contains('кран') || s.contains('вакуум'))     return Icons.vertical_align_top_rounded;
    if (s.contains('гнутьё') || s.contains('lizw'))     return Icons.architecture_outlined;
    if (s.contains('бутил') || s.contains('экструдер')) return Icons.compress_outlined;
    if (s.contains('осушитель') || s.contains('ljgz'))  return Icons.grain_outlined;
    if (s.contains('forel') || s.contains('сборк') || s.contains('герметиз')) return Icons.layers_outlined;
    if (s.contains('резк') || s.contains('bottero'))    return Icons.content_cut_outlined;
    if (s.contains('кромк') || s.contains('фаска') || s.contains('hantech')) return Icons.border_style_outlined;
    return Icons.precision_manufacturing_outlined;
  }
}
