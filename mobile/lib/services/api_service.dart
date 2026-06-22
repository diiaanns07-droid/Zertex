import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/equipment.dart';

class ApiService {
  static const String _baseUrl = 'http://194.32.142.191:8000/api';

  Future<List<Equipment>> getEquipmentList() async {
    final response = await http.get(Uri.parse('$_baseUrl/equipment/'));
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(utf8.decode(response.bodyBytes));
      return data.map((e) => Equipment.fromJson(e as Map<String, dynamic>)).toList();
    }
    throw Exception('Failed to load equipment');
  }

  Future<EquipmentDetail> getEquipmentDetail(String id) async {
    final response = await http.get(Uri.parse('$_baseUrl/equipment/$id'));
    if (response.statusCode == 200) {
      return EquipmentDetail.fromJson(
        json.decode(utf8.decode(response.bodyBytes)) as Map<String, dynamic>,
      );
    }
    throw Exception('Failed to load equipment detail');
  }

  Future<String> sendChatMessage({
    required String message,
    String? equipmentId,
  }) async {
    final response = await http.post(
      Uri.parse('$_baseUrl/chat/'),
      headers: {'Content-Type': 'application/json'},
      body: json.encode({
        'message': message,
        if (equipmentId != null) 'equipment_id': equipmentId,
      }),
    );
    if (response.statusCode == 200) {
      final data = json.decode(utf8.decode(response.bodyBytes)) as Map<String, dynamic>;
      return data['answer'] as String;
    }
    throw Exception('Chat request failed');
  }

  Future<List<Equipment>> searchEquipment(String query) async {
    final response = await http.get(
      Uri.parse('$_baseUrl/search/?q=${Uri.encodeComponent(query)}'),
    );
    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(utf8.decode(response.bodyBytes));
      return data.map((e) => Equipment.fromJson(e as Map<String, dynamic>)).toList();
    }
    throw Exception('Search failed');
  }
}
