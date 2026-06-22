import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../models/equipment.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/equipment_card.dart';
import 'equipment_screen.dart';

class EquipmentListScreen extends StatefulWidget {
  const EquipmentListScreen({super.key});

  @override
  State<EquipmentListScreen> createState() => _EquipmentListScreenState();
}

class _EquipmentListScreenState extends State<EquipmentListScreen> {
  List<Equipment> _all      = [];
  List<Equipment> _filtered = [];
  bool _loading = true;
  final _searchCtrl = TextEditingController();

  @override
  void initState() {
    super.initState();
    _searchCtrl.addListener(() => setState(() {}));
    _load();
  }

  @override
  void dispose() {
    _searchCtrl.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    try {
      final api = context.read<ApiService>();
      final list = await api.getEquipmentList();
      if (mounted) {
        setState(() { _all = list; _filtered = list; _loading = false; });
      }
    } catch (_) {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _onSearch(String q) {
    setState(() {
      _filtered = q.trim().isEmpty
          ? _all
          : _all.where((e) =>
              e.name.toLowerCase().contains(q.toLowerCase()) ||
              e.nameKz.toLowerCase().contains(q.toLowerCase()) ||
              e.short.toLowerCase().contains(q.toLowerCase())).toList();
    });
  }

  @override
  Widget build(BuildContext context) {
    final c = context.colors;
    return Scaffold(
      backgroundColor: c.bg,
      body: CustomScrollView(
        slivers: [
          _buildHeader(c),
          _buildStats(c),
          _buildList(c),
          const SliverToBoxAdapter(child: SizedBox(height: 32)),
        ],
      ),
    );
  }

  Widget _buildHeader(AppColors c) {
    return SliverAppBar(
      pinned: true,
      backgroundColor: c.surface,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      expandedHeight: 120,
      leading: IconButton(
        icon: Icon(Icons.arrow_back, color: c.t2),
        onPressed: () => Navigator.pop(context),
      ),
      title: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Оборудование',
              style: TextStyle(color: c.t1, fontSize: 17, fontWeight: FontWeight.w700, letterSpacing: -0.3)),
          if (!_loading)
            Text('${_all.length} единиц на объекте',
                style: TextStyle(color: c.t3, fontSize: 11)),
        ],
      ),
      flexibleSpace: FlexibleSpaceBar(
        background: Container(
          color: c.surface,
          alignment: Alignment.bottomCenter,
          padding: const EdgeInsets.fromLTRB(16, 0, 16, 12),
          child: _buildSearchBar(c),
        ),
      ),
      bottom: PreferredSize(
        preferredSize: const Size.fromHeight(1),
        child: Container(height: 1, color: c.border),
      ),
    );
  }

  Widget _buildSearchBar(AppColors c) {
    return Container(
      height: 44,
      decoration: BoxDecoration(
        color: c.surface2,
        borderRadius: BorderRadius.circular(14),
        border: Border.all(color: c.border),
      ),
      child: TextField(
        controller: _searchCtrl,
        onChanged: _onSearch,
        style: TextStyle(fontSize: 14, color: c.t1),
        decoration: InputDecoration(
          hintText: 'Поиск по названию...',
          hintStyle: TextStyle(color: c.t4, fontSize: 14),
          prefixIcon: Icon(Icons.search_rounded, color: c.t3, size: 18),
          suffixIcon: _searchCtrl.text.isNotEmpty
              ? IconButton(
                  icon: Icon(Icons.close_rounded, size: 16, color: c.t3),
                  onPressed: () { _searchCtrl.clear(); _onSearch(''); },
                )
              : null,
          border: InputBorder.none,
          enabledBorder: InputBorder.none,
          focusedBorder: InputBorder.none,
          filled: false,
          contentPadding: const EdgeInsets.symmetric(vertical: 12),
        ),
      ),
    );
  }

  Widget _buildStats(AppColors c) {
    if (_loading) return const SliverToBoxAdapter(child: SizedBox.shrink());

    final docsCount = _all.where((e) => e.hasFullDocs).length;
    final isFiltered = _searchCtrl.text.trim().isNotEmpty;

    return SliverToBoxAdapter(
      child: Padding(
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 4),
        child: Row(
          children: [
            _StatChip(icon: Icons.inventory_2_outlined, label: '${_all.length} единиц',    color: c.primary),
            const SizedBox(width: 8),
            _StatChip(icon: Icons.description_outlined, label: '$docsCount с документами', color: c.green),
            if (isFiltered) ...[
              const SizedBox(width: 8),
              _StatChip(icon: Icons.filter_list_rounded, label: '${_filtered.length} найдено', color: c.amber),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildList(AppColors c) {
    if (_loading) {
      return SliverFillRemaining(
        child: Center(child: CircularProgressIndicator(color: c.primary, strokeWidth: 2)),
      );
    }

    if (_filtered.isEmpty) {
      return SliverFillRemaining(
        child: Center(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.search_off_rounded, size: 48, color: c.t4),
              const SizedBox(height: 12),
              Text('Ничего не найдено', style: TextStyle(color: c.t3, fontSize: 15)),
              const SizedBox(height: 4),
              Text('Попробуйте изменить запрос', style: TextStyle(color: c.t4, fontSize: 13)),
            ],
          ),
        ),
      );
    }

    return SliverPadding(
      padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
      sliver: SliverList(
        delegate: SliverChildBuilderDelegate(
          (ctx, i) => EquipmentCard(
            equipment: _filtered[i],
            onTap: () => Navigator.push(ctx,
                MaterialPageRoute(builder: (_) => EquipmentScreen(equipment: _filtered[i]))),
          ),
          childCount: _filtered.length,
        ),
      ),
    );
  }
}

class _StatChip extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  const _StatChip({required this.icon, required this.label, required this.color});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 6),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.09),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 13, color: color),
          const SizedBox(width: 5),
          Text(label, style: TextStyle(fontSize: 12, color: color, fontWeight: FontWeight.w500)),
        ],
      ),
    );
  }
}
