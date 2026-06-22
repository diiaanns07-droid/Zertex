import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/equipment.dart';
import '../providers/theme_provider.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import 'chat_screen.dart';
import 'equipment_list_screen.dart';
import 'equipment_screen.dart';
import 'schedule_screen.dart';

// ── Navigation wrapper ────────────────────────────────────────────────────────
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _tabIndex = 0;

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Scaffold(
      backgroundColor: c.bg,
      body: IndexedStack(
        index: _tabIndex,
        children: const [
          _HomeContent(),
          ScheduleScreen(),
          ChatScreen(showBack: false),
          _ProfileContent(),
        ],
      ),
      bottomNavigationBar: _BottomNav(
        currentIndex: _tabIndex,
        onTap: (i) => setState(() => _tabIndex = i),
      ),
    );
  }
}

// ── Bottom navigation ─────────────────────────────────────────────────────────
class _BottomNav extends StatelessWidget {
  final int currentIndex;
  final ValueChanged<int> onTap;
  const _BottomNav({required this.currentIndex, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Container(
      decoration: BoxDecoration(
        color: c.surface,
        border: Border(top: BorderSide(color: c.border)),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withValues(alpha: 0.07),
            blurRadius: 20,
            offset: const Offset(0, -4),
          ),
        ],
      ),
      child: SafeArea(
        top: false,
        child: SizedBox(
          height: 60,
          child: Row(
            children: [
              _NavItem(icon: Icons.home_rounded,                index: 0, current: currentIndex, onTap: onTap),
              _NavItem(icon: Icons.calendar_today_rounded,      index: 1, current: currentIndex, onTap: onTap),
              _NavItem(icon: Icons.chat_bubble_outline_rounded, index: 2, current: currentIndex, onTap: onTap),
              _NavItem(icon: Icons.person_outline_rounded,      index: 3, current: currentIndex, onTap: onTap),
            ],
          ),
        ),
      ),
    );
  }
}

class _NavItem extends StatelessWidget {
  final IconData icon;
  final int index;
  final int current;
  final ValueChanged<int> onTap;
  const _NavItem({required this.icon, required this.index, required this.current, required this.onTap});

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final selected = index == current;
    return Expanded(
      child: GestureDetector(
        onTap: () => onTap(index),
        behavior: HitTestBehavior.opaque,
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(icon, size: 24, color: selected ? c.primary : c.t4),
            const SizedBox(height: 4),
            AnimatedContainer(
              duration: const Duration(milliseconds: 200),
              width: selected ? 5 : 0,
              height: selected ? 5 : 0,
              decoration: BoxDecoration(
                color: c.primary,
                shape: BoxShape.circle,
              ),
            ),
          ],
        ),
      ),
    );
  }
}

// ── Home content ──────────────────────────────────────────────────────────────
class _HomeContent extends StatefulWidget {
  const _HomeContent();

  @override
  State<_HomeContent> createState() => _HomeContentState();
}

class _HomeContentState extends State<_HomeContent> {
  List<Equipment> _equipment = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    try {
      final api = context.read<ApiService>();
      final list = await api.getEquipmentList();
      if (mounted) setState(() { _equipment = list; _loading = false; });
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _openEquipmentList() {
    Navigator.push(
      context,
      MaterialPageRoute(builder: (_) => const EquipmentListScreen()),
    );
  }

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return RefreshIndicator(
      onRefresh: _load,
      color: c.primary,
      child: CustomScrollView(
        slivers: [
          SliverToBoxAdapter(
            child: _IllustrationHeader(onSearchTap: _openEquipmentList),
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(20, 24, 20, 12),
              child: _SectionHeader(
                title: 'Оборудование',
                subtitle: 'Рекомендации для вас',
                actionLabel: _loading ? null : 'Все · ${_equipment.length}',
                onAction: _loading ? null : _openEquipmentList,
              ),
            ),
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: _buildGrid(),
            ),
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.fromLTRB(20, 28, 20, 12),
              child: _SectionHeader(
                title: 'Ваши задачи',
                subtitle: 'Следующие задания',
              ),
            ),
          ),
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 20),
              child: _buildTasks(),
            ),
          ),
          const SliverToBoxAdapter(child: SizedBox(height: 24)),
        ],
      ),
    );
  }

  Widget _buildGrid() {
    if (_loading) return _buildGridShimmer();

    final items = _equipment.take(4).toList();
    final blueIndex = items.indexWhere((e) => e.hasFullDocs);
    final highlighted = blueIndex == -1 ? 0 : blueIndex;

    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        childAspectRatio: 1.05,
        mainAxisSpacing: 12,
        crossAxisSpacing: 12,
      ),
      itemCount: items.length,
      itemBuilder: (ctx, i) => _EquipmentCard(
        item: _GridItem(
          name: items[i].short,
          icon: Icons.precision_manufacturing_rounded,
          isBlue: i == highlighted,
          equipment: items[i],
        ),
        onTap: () => Navigator.push(
          ctx,
          MaterialPageRoute(builder: (_) => EquipmentScreen(equipment: items[i])),
        ),
      ),
    );
  }

  Widget _buildGridShimmer() {
    return GridView.builder(
      shrinkWrap: true,
      physics: const NeverScrollableScrollPhysics(),
      gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
        crossAxisCount: 2,
        childAspectRatio: 1.05,
        mainAxisSpacing: 12,
        crossAxisSpacing: 12,
      ),
      itemCount: 4,
      itemBuilder: (_, i) => _ShimmerBox(
        borderRadius: BorderRadius.circular(20),
        height: double.infinity,
      ),
    );
  }

  Widget _buildTasks() {
    final c = context.colors;

    if (_loading) {
      return Column(
        children: List.generate(2, (_) => Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: _ShimmerBox(borderRadius: BorderRadius.circular(18), height: 100),
        )),
      );
    }

    if (_equipment.isEmpty) {
      return Padding(
        padding: const EdgeInsets.symmetric(vertical: 24),
        child: Center(
          child: Text('Нет данных', style: TextStyle(color: c.t3)),
        ),
      );
    }

    final tasks = _equipment.take(3).toList().asMap().entries.map((e) {
      return _TaskItem(
        title: 'ТО: ${e.value.short}',
        subtitle: e.value.name,
        location: 'Цех №${e.key + 1}',
        person: _responsibles[e.key % _responsibles.length],
        equipment: e.value,
      );
    }).toList();

    return Column(
      children: tasks.map((t) => Padding(
        padding: const EdgeInsets.only(bottom: 12),
        child: _TaskCard(task: t),
      )).toList(),
    );
  }

  static const _responsibles = ['Нургозинова Б.', 'Иванов А.С.', 'Петров В.Н.', 'Смирнов К.Д.'];
}

// ── Shimmer placeholder ───────────────────────────────────────────────────────
class _ShimmerBox extends StatefulWidget {
  final BorderRadius borderRadius;
  final double height;
  const _ShimmerBox({required this.borderRadius, required this.height});

  @override
  State<_ShimmerBox> createState() => _ShimmerBoxState();
}

class _ShimmerBoxState extends State<_ShimmerBox>
    with SingleTickerProviderStateMixin {
  late AnimationController _ctrl;
  late Animation<double> _anim;

  @override
  void initState() {
    super.initState();
    _ctrl = AnimationController(vsync: this, duration: const Duration(milliseconds: 1200))
      ..repeat(reverse: true);
    _anim = CurvedAnimation(parent: _ctrl, curve: Curves.easeInOut);
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return AnimatedBuilder(
      animation: _anim,
      builder: (_, __) => Container(
        height: widget.height,
        decoration: BoxDecoration(
          borderRadius: widget.borderRadius,
          color: Color.lerp(c.surface2, c.surface3, _anim.value),
        ),
      ),
    );
  }
}

// ── Illustration header ───────────────────────────────────────────────────────
class _IllustrationHeader extends StatelessWidget {
  final VoidCallback onSearchTap;
  const _IllustrationHeader({required this.onSearchTap});

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final top = MediaQuery.of(context).padding.top;
    return Stack(
      children: [
        Container(
          height: 218 + top,
          width: double.infinity,
          decoration: BoxDecoration(
            color: c.illBg,
            borderRadius: const BorderRadius.vertical(bottom: Radius.circular(28)),
          ),
          child: ClipRRect(
            borderRadius: const BorderRadius.vertical(bottom: Radius.circular(28)),
            child: CustomPaint(painter: _FactoryPainter(
              primary: c.primary,
              primaryDk: c.primaryDk,
              illBg: c.illBg,
              t3: c.t3,
              t2: c.t2,
            )),
          ),
        ),
        Positioned(
          top: top + 14,
          left: 18,
          child: GestureDetector(
            onTap: onSearchTap,
            child: Container(
              width: 42, height: 42,
              decoration: BoxDecoration(
                color: c.isDark
                    ? c.surface.withValues(alpha: 0.85)
                    : Colors.white.withValues(alpha: 0.72),
                borderRadius: BorderRadius.circular(12),
                boxShadow: [
                  BoxShadow(
                    color: Colors.black.withValues(alpha: 0.08),
                    blurRadius: 8,
                    offset: const Offset(0, 2),
                  ),
                ],
              ),
              child: Icon(Icons.search_rounded, color: c.t2, size: 20),
            ),
          ),
        ),
      ],
    );
  }
}

// ── Factory illustration ──────────────────────────────────────────────────────
class _FactoryPainter extends CustomPainter {
  final Color primary, primaryDk, illBg, t3, t2;
  const _FactoryPainter({
    required this.primary,
    required this.primaryDk,
    required this.illBg,
    required this.t3,
    required this.t2,
  });

  @override
  void paint(Canvas canvas, Size size) {
    final p = Paint()..style = PaintingStyle.fill;
    final w = size.width;
    final h = size.height;

    p.color = const Color(0xFFB2C4DC).withValues(alpha: 0.65);
    canvas.drawCircle(Offset(w * 0.22, h * 0.09), h * 0.10, p);
    canvas.drawCircle(Offset(w * 0.31, h * 0.05), h * 0.085, p);
    canvas.drawCircle(Offset(w * 0.14, h * 0.11), h * 0.075, p);
    canvas.drawCircle(Offset(w * 0.40, h * 0.11), h * 0.070, p);
    canvas.drawCircle(Offset(w * 0.47, h * 0.07), h * 0.055, p);

    p.color = primaryDk;
    canvas.drawRRect(RRect.fromLTRBR(w*0.18, h*0.19, w*0.245, h*0.44, const Radius.circular(4)), p);
    canvas.drawRRect(RRect.fromLTRBR(w*0.305, h*0.25, w*0.368, h*0.44, const Radius.circular(4)), p);

    p.color = primary;
    canvas.drawRRect(RRect.fromLTRBR(w*0.07, h*0.42, w*0.56, h*1.05, const Radius.circular(6)), p);

    p.color = Colors.white.withValues(alpha: 0.20);
    for (int row = 0; row < 2; row++) {
      for (int col = 0; col < 4; col++) {
        final wx = w * 0.095 + col * (w * 0.114);
        final wy = h * 0.51 + row * (h * 0.23);
        canvas.drawRRect(RRect.fromLTRBR(wx, wy, wx + w*0.086, wy + h*0.16, const Radius.circular(3)), p);
      }
    }

    p.color = primaryDk;
    canvas.drawRRect(RRect.fromLTRBR(w*0.47, h*0.56, w*0.63, h*1.05, const Radius.circular(5)), p);
    p.color = Colors.white.withValues(alpha: 0.14);
    canvas.drawRRect(RRect.fromLTRBR(w*0.505, h*0.64, w*0.595, h*0.83, const Radius.circular(3)), p);

    _drawGear(canvas, Offset(w*0.77, h*0.42), h*0.22, 10, t3);
    _drawGear(canvas, Offset(w*0.895, h*0.62), h*0.145, 8, t2);

    final bx = w*0.705; final by = h*0.74; final bw = w*0.235; final bh = h*0.30;
    p.color = t2;
    canvas.drawRRect(RRect.fromLTRBR(bx, by+bh*0.62, bx+bw, by+bh, const Radius.circular(3)), p);
    p.color = t3;
    canvas.drawRRect(RRect.fromLTRBR(bx+bw*0.08, by+bh*0.38, bx+bw*0.92, by+bh*0.66, const Radius.circular(3)), p);
    p.color = t2.withValues(alpha: 0.7);
    canvas.drawRRect(RRect.fromLTRBR(bx+bw*0.04, by+bh*0.17, bx+bw*0.96, by+bh*0.42, const Radius.circular(3)), p);
    p.color = primary;
    canvas.drawRRect(RRect.fromLTRBR(bx+bw*0.12, by, bx+bw*0.88, by+bh*0.22, const Radius.circular(3)), p);
  }

  void _drawGear(Canvas canvas, Offset center, double radius, int teeth, Color color) {
    final p = Paint()..style = PaintingStyle.fill..color = color;
    final innerR = radius * 0.82;
    final outerR = radius * 1.22;
    final half   = math.pi / teeth * 0.65;
    for (int i = 0; i < teeth; i++) {
      final angle = i * 2 * math.pi / teeth;
      final path = Path()
        ..moveTo(center.dx + innerR * math.cos(angle - half), center.dy + innerR * math.sin(angle - half))
        ..lineTo(center.dx + outerR * math.cos(angle - half*0.4), center.dy + outerR * math.sin(angle - half*0.4))
        ..lineTo(center.dx + outerR * math.cos(angle + half*0.4), center.dy + outerR * math.sin(angle + half*0.4))
        ..lineTo(center.dx + innerR * math.cos(angle + half), center.dy + innerR * math.sin(angle + half))
        ..close();
      canvas.drawPath(path, p);
    }
    canvas.drawCircle(center, innerR, p);
    p.color = illBg;
    canvas.drawCircle(center, radius * 0.38, p);
  }

  @override
  bool shouldRepaint(_FactoryPainter old) =>
      old.primary != primary || old.illBg != illBg;
}

// ── Section header ────────────────────────────────────────────────────────────
class _SectionHeader extends StatelessWidget {
  final String title;
  final String subtitle;
  final String? actionLabel;
  final VoidCallback? onAction;

  const _SectionHeader({
    required this.title,
    required this.subtitle,
    this.actionLabel,
    this.onAction,
  });

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Row(
      crossAxisAlignment: CrossAxisAlignment.end,
      children: [
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                title,
                style: TextStyle(
                  fontSize: 22, fontWeight: FontWeight.w800,
                  color: c.t1, letterSpacing: -0.5,
                ),
              ),
              const SizedBox(height: 3),
              Text(subtitle, style: TextStyle(fontSize: 13, color: c.t3)),
            ],
          ),
        ),
        if (actionLabel != null && onAction != null)
          GestureDetector(
            onTap: onAction,
            child: Container(
              padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
              decoration: BoxDecoration(
                color: c.primary.withValues(alpha: 0.09),
                borderRadius: BorderRadius.circular(20),
              ),
              child: Text(
                actionLabel!,
                style: TextStyle(
                  color: c.primary, fontSize: 12, fontWeight: FontWeight.w600,
                ),
              ),
            ),
          ),
      ],
    );
  }
}

// ── Equipment grid card ───────────────────────────────────────────────────────
class _GridItem {
  final String name;
  final IconData icon;
  final bool isBlue;
  final Equipment? equipment;
  const _GridItem({required this.name, required this.icon, required this.isBlue, this.equipment});
}

class _EquipmentCard extends StatefulWidget {
  final _GridItem item;
  final VoidCallback? onTap;
  const _EquipmentCard({required this.item, this.onTap});

  @override
  State<_EquipmentCard> createState() => _EquipmentCardState();
}

class _EquipmentCardState extends State<_EquipmentCard> {
  bool _pressed = false;

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final bg = widget.item.isBlue ? c.primary : c.cardDark;
    return GestureDetector(
      onTap: widget.onTap,
      onTapDown: (_) => setState(() => _pressed = true),
      onTapUp: (_) => setState(() => _pressed = false),
      onTapCancel: () => setState(() => _pressed = false),
      child: AnimatedScale(
        scale: _pressed ? 0.96 : 1.0,
        duration: const Duration(milliseconds: 120),
        child: ClipRRect(
          borderRadius: BorderRadius.circular(20),
          child: Container(
            color: bg,
            child: Stack(
              children: [
                Positioned(
                  right: -10, bottom: -10,
                  child: Container(
                    width: 64, height: 64,
                    decoration: const BoxDecoration(
                      color: Color(0x17FFFFFF),
                      shape: BoxShape.circle,
                    ),
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.all(14),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Row(
                        mainAxisAlignment: MainAxisAlignment.spaceBetween,
                        children: [
                          Container(
                            width: 38, height: 38,
                            decoration: const BoxDecoration(
                              color: Color(0x2EFFFFFF),
                              borderRadius: BorderRadius.all(Radius.circular(10)),
                            ),
                            child: Icon(widget.item.icon, color: Colors.white, size: 18),
                          ),
                          const Icon(Icons.more_vert_rounded, color: Colors.white54, size: 18),
                        ],
                      ),
                      const Spacer(),
                      Text(
                        widget.item.name,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: const TextStyle(
                          color: Colors.white, fontSize: 13,
                          fontWeight: FontWeight.w700, letterSpacing: -0.2,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

// ── Task card ─────────────────────────────────────────────────────────────────
class _TaskItem {
  final String title, subtitle, location, person;
  final Equipment? equipment;
  const _TaskItem({
    required this.title, required this.subtitle,
    required this.location, required this.person, this.equipment,
  });
}

class _TaskCard extends StatelessWidget {
  final _TaskItem task;
  const _TaskCard({required this.task});

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return GestureDetector(
      onTap: task.equipment != null
          ? () => Navigator.push(context,
                MaterialPageRoute(builder: (_) => EquipmentScreen(equipment: task.equipment!)))
          : null,
      child: Container(
        padding: const EdgeInsets.all(16),
        decoration: BoxDecoration(
          color: c.surface,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(color: c.border),
          boxShadow: [
            BoxShadow(color: Colors.black.withValues(alpha: 0.04), blurRadius: 8, offset: const Offset(0, 2)),
          ],
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                Expanded(
                  child: Text(task.title,
                    style: TextStyle(fontSize: 15, fontWeight: FontWeight.w700, color: c.t1, letterSpacing: -0.2)),
                ),
                Icon(Icons.more_vert_rounded, color: c.t4, size: 18),
              ],
            ),
            const SizedBox(height: 5),
            Text(task.subtitle, maxLines: 1, overflow: TextOverflow.ellipsis,
                style: TextStyle(fontSize: 13, color: c.t3)),
            const SizedBox(height: 12),
            Row(
              children: [
                Icon(Icons.location_on_outlined, size: 13, color: c.t4),
                const SizedBox(width: 4),
                Text(task.location, style: TextStyle(fontSize: 12, color: c.t3)),
                const SizedBox(width: 14),
                Container(
                  width: 18, height: 18,
                  decoration: BoxDecoration(
                    color: c.primary.withValues(alpha: 0.14),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(Icons.person_outline_rounded, size: 11, color: c.primary),
                ),
                const SizedBox(width: 5),
                Text(task.person, style: TextStyle(fontSize: 12, color: c.t3)),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

// ── Profile screen ────────────────────────────────────────────────────────────
class _ProfileContent extends StatelessWidget {
  const _ProfileContent();

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    final tp = context.watch<ThemeProvider>();
    final top = MediaQuery.of(context).padding.top;
    final bottom = MediaQuery.of(context).padding.bottom;

    return Scaffold(
      backgroundColor: c.bg,
      body: SingleChildScrollView(
        padding: EdgeInsets.fromLTRB(20, top + 24, 20, bottom + 24),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header
            Row(
              children: [
                Container(
                  width: 56, height: 56,
                  decoration: BoxDecoration(
                    gradient: LinearGradient(colors: [c.primary, c.primaryDk]),
                    shape: BoxShape.circle,
                  ),
                  child: const Icon(Icons.person_rounded, color: Colors.white, size: 28),
                ),
                const SizedBox(width: 14),
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text('EuroGlass',
                        style: TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: c.t1)),
                    Text('Оператор · Цех №1',
                        style: TextStyle(fontSize: 13, color: c.t3)),
                  ],
                ),
              ],
            ),

            const SizedBox(height: 32),

            // Theme section label
            Text('Тема оформления',
                style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600,
                    color: c.t3, letterSpacing: 0.4)),
            const SizedBox(height: 14),

            // Theme cards grid
            GridView.count(
              shrinkWrap: true,
              physics: const NeverScrollableScrollPhysics(),
              crossAxisCount: 2,
              crossAxisSpacing: 12,
              mainAxisSpacing: 12,
              childAspectRatio: 1.35,
              children: [
                _ThemeCard(
                  variant: AppThemeVariant.light,
                  label: 'Светлая',
                  colors: AppColors.light,
                  selected: tp.variant == AppThemeVariant.light,
                  onTap: () => tp.setVariant(AppThemeVariant.light),
                ),
                _ThemeCard(
                  variant: AppThemeVariant.fuchsia,
                  label: 'Фуксия',
                  colors: AppColors.fuchsia,
                  selected: tp.variant == AppThemeVariant.fuchsia,
                  onTap: () => tp.setVariant(AppThemeVariant.fuchsia),
                ),
                _ThemeCard(
                  variant: AppThemeVariant.darkBlue,
                  label: 'Тёмно-синяя',
                  colors: AppColors.darkBlue,
                  selected: tp.variant == AppThemeVariant.darkBlue,
                  onTap: () => tp.setVariant(AppThemeVariant.darkBlue),
                ),
                _ThemeCard(
                  variant: AppThemeVariant.orange,
                  label: 'Оранжевая',
                  colors: AppColors.orange,
                  selected: tp.variant == AppThemeVariant.orange,
                  onTap: () => tp.setVariant(AppThemeVariant.orange),
                ),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

// ── Theme selector card ───────────────────────────────────────────────────────
class _ThemeCard extends StatelessWidget {
  final AppThemeVariant variant;
  final String label;
  final AppColors colors;
  final bool selected;
  final VoidCallback onTap;

  const _ThemeCard({
    required this.variant,
    required this.label,
    required this.colors,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return GestureDetector(
      onTap: onTap,
      child: AnimatedContainer(
        duration: const Duration(milliseconds: 200),
        decoration: BoxDecoration(
          color: c.surface,
          borderRadius: BorderRadius.circular(18),
          border: Border.all(
            color: selected ? c.primary : c.border,
            width: selected ? 2.5 : 1,
          ),
          boxShadow: selected
              ? [BoxShadow(color: c.primary.withValues(alpha: 0.20), blurRadius: 12, offset: const Offset(0, 4))]
              : [BoxShadow(color: Colors.black.withValues(alpha: 0.04), blurRadius: 6, offset: const Offset(0, 2))],
        ),
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Color preview strip
            Container(
              width: double.infinity,
              height: 36,
              margin: const EdgeInsets.fromLTRB(12, 12, 12, 0),
              decoration: BoxDecoration(
                color: colors.bg,
                borderRadius: BorderRadius.circular(10),
              ),
              child: Row(
                children: [
                  Expanded(
                    flex: 2,
                    child: Container(
                      decoration: BoxDecoration(
                        color: colors.primary,
                        borderRadius: const BorderRadius.only(
                          topLeft: Radius.circular(10),
                          bottomLeft: Radius.circular(10),
                        ),
                      ),
                    ),
                  ),
                  Expanded(
                    flex: 3,
                    child: Container(
                      decoration: BoxDecoration(
                        color: colors.surface,
                        borderRadius: const BorderRadius.only(
                          topRight: Radius.circular(10),
                          bottomRight: Radius.circular(10),
                        ),
                      ),
                      child: Row(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Container(width: 6, height: 6,
                              decoration: BoxDecoration(color: colors.t3, shape: BoxShape.circle)),
                          const SizedBox(width: 4),
                          Container(width: 18, height: 4,
                              decoration: BoxDecoration(color: colors.t4, borderRadius: BorderRadius.circular(2))),
                        ],
                      ),
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 8),
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Text(label,
                    style: TextStyle(
                        fontSize: 12, fontWeight: FontWeight.w600,
                        color: selected ? c.primary : c.t2)),
                if (selected) ...[
                  const SizedBox(width: 4),
                  Icon(Icons.check_circle_rounded, size: 14, color: c.primary),
                ],
              ],
            ),
          ],
        ),
      ),
    );
  }
}
