import 'dart:math';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/equipment.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import 'equipment_screen.dart';

class ScheduleScreen extends StatefulWidget {
  const ScheduleScreen({super.key});

  @override
  State<ScheduleScreen> createState() => _ScheduleScreenState();
}

class _ScheduleScreenState extends State<ScheduleScreen> {
  late DateTime _selected;
  late DateTime _weekStart;

  List<Equipment> _equipment = [];
  bool _loading = true;

  static const _monthsRu  = ['янв','фев','мар','апр','май','июн','июл','авг','сен','окт','ноя','дек'];
  static const _daysRu    = ['','Пн','Вт','Ср','Чт','Пт','Сб','Вс'];
  static const _daysShort = ['вс','пн','вт','ср','чт','пт','сб'];

  static const _startTimes = ['08:00', '10:30', '13:00', '15:30'];
  static const _endTimes   = ['10:00', '12:00', '15:00', '17:00'];
  static const _responsibles = [
    'Нургозинова Б.',
    'Иванов А.С.',
    'Петров В.Н.',
    'Смирнов К.Д.',
  ];

  @override
  void initState() {
    super.initState();
    _selected  = DateTime.now();
    _weekStart = _monday(_selected);
    _load();
  }

  DateTime _monday(DateTime d) => d.subtract(Duration(days: d.weekday - 1));

  Future<void> _load() async {
    try {
      final api = context.read<ApiService>();
      final list = await api.getEquipmentList();
      if (mounted) setState(() { _equipment = list; _loading = false; });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  // Generate tasks for _selected day from real equipment list.
  // Different days → different order via date-seeded shuffle.
  List<_Task> _tasksForDay() {
    if (_equipment.isEmpty) return [];

    final seed = _selected.year * 10000 + _selected.month * 100 + _selected.day;
    final shuffled = List<Equipment>.from(_equipment)..shuffle(Random(seed));
    final count = min(4, shuffled.length);

    return List.generate(count, (i) {
      final eq = shuffled[i];
      return _Task(
        startTime:   _startTimes[i],
        endTime:     _endTimes[i],
        title:       'ТО: ${eq.short}',
        subtitle:    eq.name,
        location:    'Цех №${(seed + i) % 3 + 1}',
        person:      _responsibles[i % _responsibles.length],
        isDark:      i % 2 == 0,
        hasAccent:   i == 2,
        equipment:   eq,
      );
    });
  }

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Scaffold(
      backgroundColor: c.bg,
      body: Column(
        children: [
          _buildHeader(),
          _buildWeekStrip(),
          _buildTableLabel(),
          Expanded(child: _buildList()),
        ],
      ),
    );
  }

  // ── Date header ─────────────────────────────────────────────────────────────
  Widget _buildHeader() {
    final c = context.colors;
    final top = MediaQuery.of(context).padding.top;
    return Container(
      color: c.surface,
      padding: EdgeInsets.fromLTRB(20, top + 20, 20, 16),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.end,
        children: [
          Text(
            '${_selected.day}',
            style: TextStyle(
              fontSize: 54, fontWeight: FontWeight.w900,
              color: c.t1, letterSpacing: -2, height: 1.0,
            ),
          ),
          const SizedBox(width: 10),
          Padding(
            padding: const EdgeInsets.only(bottom: 6),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  _daysRu[_selected.weekday],
                  style: TextStyle(fontSize: 14, color: c.t2, fontWeight: FontWeight.w500),
                ),
                Text(
                  '${_monthsRu[_selected.month - 1]} ${_selected.year}',
                  style: TextStyle(fontSize: 12, color: c.t3),
                ),
              ],
            ),
          ),
          const Spacer(),
          GestureDetector(
            onTap: () {
              final now = DateTime.now();
              setState(() {
                _selected  = now;
                _weekStart = _monday(now);
              });
            },
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 10),
              decoration: BoxDecoration(
                color: c.primary.withValues(alpha: 0.10),
                borderRadius: BorderRadius.circular(22),
              ),
              child: Text(
                'Сегодня',
                style: TextStyle(color: c.primary, fontSize: 14, fontWeight: FontWeight.w600),
              ),
            ),
          ),
        ],
      ),
    );
  }

  // ── Week strip ──────────────────────────────────────────────────────────────
  Widget _buildWeekStrip() {
    final c = context.colors;
    return Container(
      color: c.surface,
      padding: const EdgeInsets.fromLTRB(10, 4, 10, 16),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceBetween,
        children: List.generate(7, (i) {
          // weekStart is Monday (weekday=1), we show Mon..Sun
          final day = _weekStart.add(Duration(days: i));
          final isSelected = day.day == _selected.day &&
              day.month == _selected.month &&
              day.year == _selected.year;
          return GestureDetector(
            onTap: () => setState(() => _selected = day),
            child: SizedBox(
              width: 40,
              child: Column(
                children: [
                  Text(
                    _daysShort[day.weekday % 7].toUpperCase(),
                    style: TextStyle(
                      fontSize: 11, fontWeight: FontWeight.w600,
                      color: isSelected ? c.primary : c.t4,
                      letterSpacing: 0.4,
                    ),
                  ),
                  const SizedBox(height: 5),
                  Container(
                    width: 36, height: 36,
                    decoration: BoxDecoration(
                      color: isSelected ? c.primary : Colors.transparent,
                      borderRadius: BorderRadius.circular(10),
                    ),
                    alignment: Alignment.center,
                    child: Text(
                      '${day.day}',
                      style: TextStyle(
                        fontSize: 14, fontWeight: FontWeight.w600,
                        color: isSelected ? Colors.white : c.t2,
                      ),
                    ),
                  ),
                ],
              ),
            ),
          );
        }),
      ),
    );
  }

  // ── Table label ─────────────────────────────────────────────────────────────
  Widget _buildTableLabel() {
    final c = context.colors;
    return Container(
      color: c.surface,
      padding: const EdgeInsets.fromLTRB(20, 0, 20, 12),
      child: Row(
        children: [
          SizedBox(
            width: 52,
            child: Text('Время',
                style: TextStyle(fontSize: 12, color: c.t4, fontWeight: FontWeight.w500)),
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text('Задача',
                    style: TextStyle(fontSize: 12, color: c.t4, fontWeight: FontWeight.w500)),
                Icon(Icons.sort_rounded, size: 18, color: c.t4),
              ],
            ),
          ),
        ],
      ),
    );
  }

  // ── Task list ───────────────────────────────────────────────────────────────
  Widget _buildList() {
    final c = context.colors;
    if (_loading) {
      return Center(
        child: CircularProgressIndicator(color: c.primary, strokeWidth: 2),
      );
    }

    final tasks = _tasksForDay();

    if (tasks.isEmpty) {
      return Center(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.event_available_rounded, size: 48, color: c.t4),
            const SizedBox(height: 12),
            Text('Задач на этот день нет',
                style: TextStyle(color: c.t3, fontSize: 15)),
          ],
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _load,
      color: c.primary,
      child: ListView.builder(
        padding: const EdgeInsets.fromLTRB(20, 12, 20, 24),
        itemCount: tasks.length,
        itemBuilder: (context, i) {
          final t = tasks[i];
          return Padding(
            padding: const EdgeInsets.only(bottom: 16),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                // Time column
                SizedBox(
                  width: 52,
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(t.startTime,
                          style: TextStyle(
                              fontSize: 13, fontWeight: FontWeight.w600, color: c.t1)),
                      const SizedBox(height: 3),
                      Text(t.endTime,
                          style: TextStyle(fontSize: 12, color: c.t3)),
                    ],
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(child: _ScheduleCard(task: t)),
              ],
            ),
          );
        },
      ),
    );
  }
}

// ── Data model ────────────────────────────────────────────────────────────────
class _Task {
  final String startTime, endTime, title, subtitle, location, person;
  final bool isDark, hasAccent;
  final Equipment? equipment;

  const _Task({
    required this.startTime,
    required this.endTime,
    required this.title,
    required this.subtitle,
    required this.location,
    required this.person,
    required this.isDark,
    required this.hasAccent,
    this.equipment,
  });
}

// ── Schedule card ─────────────────────────────────────────────────────────────
class _ScheduleCard extends StatelessWidget {
  final _Task task;
  const _ScheduleCard({required this.task});

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final bg            = task.isDark ? c.cardDark : c.cardLight;
    final textPrimary   = task.isDark ? Colors.white  : c.t1;
    final textSecondary = task.isDark ? Colors.white70 : c.t3;
    final iconColor     = task.isDark ? Colors.white54 : c.t4;
    final avatarBg      = task.isDark
        ? Colors.white.withValues(alpha: 0.18)
        : c.primary.withValues(alpha: 0.14);
    final avatarIcon    = task.isDark ? Colors.white70 : c.primary;

    return GestureDetector(
      onTap: task.equipment != null
          ? () => Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => EquipmentScreen(equipment: task.equipment!),
                ),
              )
          : null,
      child: ClipRRect(
        borderRadius: BorderRadius.circular(18),
        child: Stack(
          children: [
            // Accent circles (only for hasAccent cards)
            if (task.hasAccent) ...[
              Positioned(
                right: -18, bottom: -18,
                child: Container(
                  width: 68, height: 68,
                  decoration: BoxDecoration(
                    color: c.primary.withValues(alpha: 0.32),
                    shape: BoxShape.circle,
                  ),
                ),
              ),
              Positioned(
                right: -28, bottom: -28,
                child: Container(
                  width: 68, height: 68,
                  decoration: BoxDecoration(
                    color: c.primary.withValues(alpha: 0.18),
                    shape: BoxShape.circle,
                  ),
                ),
              ),
            ],
            // Content
            Container(
              width: double.infinity,
              color: bg,
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          task.title,
                          style: TextStyle(
                            fontSize: 15, fontWeight: FontWeight.w700,
                            color: textPrimary, letterSpacing: -0.2,
                          ),
                        ),
                      ),
                      Icon(Icons.more_vert_rounded, color: iconColor, size: 18),
                    ],
                  ),
                  const SizedBox(height: 5),
                  Text(task.subtitle,
                      maxLines: 1,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontSize: 12, color: textSecondary)),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Icon(Icons.location_on_outlined, size: 13, color: iconColor),
                      const SizedBox(width: 4),
                      Text(task.location,
                          style: TextStyle(fontSize: 12, color: textSecondary)),
                    ],
                  ),
                  const SizedBox(height: 7),
                  Row(
                    children: [
                      Container(
                        width: 18, height: 18,
                        decoration: BoxDecoration(color: avatarBg, shape: BoxShape.circle),
                        child: Icon(Icons.person_outline_rounded, size: 11, color: avatarIcon),
                      ),
                      const SizedBox(width: 5),
                      Text(task.person,
                          style: TextStyle(fontSize: 12, color: textSecondary)),
                    ],
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
