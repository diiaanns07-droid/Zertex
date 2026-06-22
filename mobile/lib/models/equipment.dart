class Equipment {
  final String id;
  final String name;
  final String nameKz;
  final String short;
  final bool hasFullDocs;

  const Equipment({
    required this.id,
    required this.name,
    required this.nameKz,
    required this.short,
    required this.hasFullDocs,
  });

  factory Equipment.fromJson(Map<String, dynamic> json) => Equipment(
        id: json['id'] as String,
        name: json['name'] as String,
        nameKz: json['name_kz'] as String,
        short: json['short'] as String,
        hasFullDocs: json['has_full_docs'] as bool,
      );
}

class ChecklistItem {
  final int id;
  final String step;
  final String stepKz;
  final bool critical;

  const ChecklistItem({
    required this.id,
    required this.step,
    required this.stepKz,
    required this.critical,
  });

  factory ChecklistItem.fromJson(Map<String, dynamic> json) => ChecklistItem(
        id: json['id'] as int,
        step: json['step'] as String,
        stepKz: json['step_kz'] as String,
        critical: json['critical'] as bool,
      );
}

class EquipmentDetail {
  final String id;
  final String name;
  final String nameKz;
  final String short;
  final String? description;
  final List<ChecklistItem> checklist;

  const EquipmentDetail({
    required this.id,
    required this.name,
    required this.nameKz,
    required this.short,
    this.description,
    required this.checklist,
  });

  factory EquipmentDetail.fromJson(Map<String, dynamic> json) => EquipmentDetail(
        id: json['id'] as String,
        name: json['name'] as String,
        nameKz: json['name_kz'] as String,
        short: json['short'] as String,
        description: json['description'] as String?,
        checklist: (json['checklist'] as List<dynamic>)
            .map((e) => ChecklistItem.fromJson(e as Map<String, dynamic>))
            .toList(),
      );
}

class ChatMessage {
  final String text;
  final bool isUser;
  final DateTime time;

  const ChatMessage({
    required this.text,
    required this.isUser,
    required this.time,
  });
}
