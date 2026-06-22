import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/equipment.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/checklist_item.dart';
import 'chat_screen.dart';

class EquipmentScreen extends StatefulWidget {
  final Equipment equipment;
  const EquipmentScreen({super.key, required this.equipment});

  @override
  State<EquipmentScreen> createState() => _EquipmentScreenState();
}

class _EquipmentScreenState extends State<EquipmentScreen>
    with SingleTickerProviderStateMixin {
  EquipmentDetail? _detail;
  bool _loading = true;
  late TabController _tabController;
  final Set<int> _checkedItems = {};

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 2, vsync: this);
    _loadDetail();
  }

  @override
  void dispose() {
    _tabController.dispose();
    super.dispose();
  }

  Future<void> _loadDetail() async {
    try {
      final api = context.read<ApiService>();
      final detail = await api.getEquipmentDetail(widget.equipment.id);
      setState(() { _detail = detail; _loading = false; });
    } catch (_) {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Scaffold(
      backgroundColor: c.bg,
      appBar: _buildAppBar(c),
      body: _loading
          ? Center(child: CircularProgressIndicator(color: c.primary, strokeWidth: 2))
          : TabBarView(
              controller: _tabController,
              children: [_buildChecklist(), _buildDescription()],
            ),
    );
  }

  PreferredSizeWidget _buildAppBar(AppColors c) {
    return AppBar(
      backgroundColor: c.surface,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      scrolledUnderElevation: 0,
      leading: IconButton(
        icon: Icon(Icons.arrow_back, color: c.t2),
        onPressed: () => Navigator.pop(context),
      ),
      title: Text(
        widget.equipment.short,
        style: TextStyle(color: c.t1, fontSize: 16, fontWeight: FontWeight.w600, letterSpacing: -0.2),
        overflow: TextOverflow.ellipsis,
      ),
      actions: [
        GestureDetector(
          onTap: () => Navigator.push(context, MaterialPageRoute(
            builder: (_) => ChatScreen(
              equipmentId: widget.equipment.id,
              equipmentName: widget.equipment.short,
            ),
          )),
          child: Container(
            margin: const EdgeInsets.only(right: 12),
            padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 7),
            decoration: BoxDecoration(
              color: c.primary.withValues(alpha: 0.10),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(color: c.primary.withValues(alpha: 0.25)),
            ),
            child: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.smart_toy_outlined, color: c.primary, size: 15),
                const SizedBox(width: 5),
                Text('AI', style: TextStyle(color: c.primary, fontSize: 12, fontWeight: FontWeight.w600)),
              ],
            ),
          ),
        ),
      ],
      bottom: TabBar(
        controller: _tabController,
        indicatorColor: c.primary,
        indicatorWeight: 2,
        labelColor: c.primary,
        unselectedLabelColor: c.t3,
        dividerColor: c.border,
        labelStyle: const TextStyle(fontSize: 13, fontWeight: FontWeight.w600),
        unselectedLabelStyle: const TextStyle(fontSize: 13, fontWeight: FontWeight.w500),
        tabs: const [
          Tab(icon: Icon(Icons.checklist, size: 18), text: 'Чеклист'),
          Tab(icon: Icon(Icons.info_outline, size: 18), text: 'Описание'),
        ],
      ),
    );
  }

  Widget _buildChecklist() {
    final c = context.colors;
    final checklist = _detail?.checklist ?? [];
    if (checklist.isEmpty) {
      return Center(child: Text('Чеклист недоступен', style: TextStyle(color: c.t3)));
    }

    List<ChecklistItem> sorted(Iterable<ChecklistItem> src) {
      final items = src.toList();
      items.sort((a, b) {
        final aChecked = _checkedItems.contains(a.id) ? 1 : 0;
        final bChecked = _checkedItems.contains(b.id) ? 1 : 0;
        return aChecked.compareTo(bChecked);
      });
      return items;
    }

    final critical = sorted(checklist.where((e) => e.critical));
    final normal   = sorted(checklist.where((e) => !e.critical));
    final done  = _checkedItems.length;
    final total = checklist.length;

    Widget itemTile(ChecklistItem item) => ChecklistItemWidget(
          key: ValueKey(item.id),
          item: item,
          checked: _checkedItems.contains(item.id),
          onChanged: (v) => setState(() {
            v! ? _checkedItems.add(item.id) : _checkedItems.remove(item.id);
          }),
        );

    return Column(
      children: [
        _buildProgress(done, total, c),
        Expanded(
          child: ListView(
            padding: EdgeInsets.fromLTRB(16, 0, 16, MediaQuery.of(context).padding.bottom + 24),
            children: [
              if (critical.isNotEmpty) ...[
                _sectionLabel('Критические проверки', c.red),
                ...critical.map(itemTile),
                const SizedBox(height: 8),
              ],
              if (normal.isNotEmpty) ...[
                _sectionLabel('Стандартные проверки', c.t3),
                ...normal.map(itemTile),
              ],
              const SizedBox(height: 16),
              if (done == total && total > 0)
                Container(
                  padding: const EdgeInsets.all(16),
                  decoration: BoxDecoration(
                    color: c.green.withValues(alpha: 0.08),
                    borderRadius: BorderRadius.circular(20),
                    border: Border.all(color: c.green.withValues(alpha: 0.25)),
                  ),
                  child: Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      Icon(Icons.check_circle_outline_rounded, color: c.green, size: 18),
                      const SizedBox(width: 8),
                      Text('Все проверки выполнены',
                          style: TextStyle(color: c.green, fontWeight: FontWeight.w600, fontSize: 14)),
                    ],
                  ),
                ),
            ],
          ),
        ),
      ],
    );
  }

  Widget _buildProgress(int done, int total, AppColors c) {
    final pct = total > 0 ? done / total : 0.0;
    return Container(
      margin: const EdgeInsets.fromLTRB(16, 16, 16, 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: c.surface,
        borderRadius: BorderRadius.circular(20),
        border: Border.all(color: c.border),
        boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.04), blurRadius: 8, offset: const Offset(0, 2))],
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text('Прогресс смены', style: TextStyle(color: c.t2, fontSize: 13)),
              Text('$done / $total', style: TextStyle(color: c.t1, fontWeight: FontWeight.w700, fontSize: 14)),
            ],
          ),
          const SizedBox(height: 10),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: pct,
              minHeight: 5,
              backgroundColor: c.surface2,
              valueColor: AlwaysStoppedAnimation(pct >= 1.0 ? c.green : c.primary),
            ),
          ),
        ],
      ),
    );
  }

  Widget _sectionLabel(String title, Color color) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8, top: 4),
      child: Row(
        children: [
          Container(
            width: 3, height: 14,
            margin: const EdgeInsets.only(right: 8),
            decoration: BoxDecoration(color: color, borderRadius: BorderRadius.circular(2)),
          ),
          Text(title,
              style: TextStyle(color: color, fontWeight: FontWeight.w600, fontSize: 12, letterSpacing: 0.4)),
        ],
      ),
    );
  }

  Widget _buildDescription() {
    final c = context.colors;
    final desc = _detail?.description;
    if (desc == null || desc.isEmpty) {
      return Center(child: Text('Описание недоступно', style: TextStyle(color: c.t3)));
    }
    return SingleChildScrollView(
      padding: EdgeInsets.fromLTRB(16, 16, 16, MediaQuery.of(context).padding.bottom + 16),
      child: Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(
          color: c.surface,
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: c.border),
          boxShadow: [BoxShadow(color: Colors.black.withValues(alpha: 0.04), blurRadius: 8, offset: const Offset(0, 2))],
        ),
        child: SelectableText(desc, style: TextStyle(fontSize: 14, height: 1.7, color: c.t1)),
      ),
    );
  }
}
