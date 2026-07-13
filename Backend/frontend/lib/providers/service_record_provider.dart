import 'package:flutter/material.dart';
import '../models/service_record_model.dart';
import '../services/service_record_service.dart';

class ServiceRecordProvider extends ChangeNotifier {
  final ServiceRecordService _service = ServiceRecordService();

  List<ServiceRecordModel> records = [];
  bool isLoading = false;
  String? error;

  Future<void> fetchCustomerServices(int customerId) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      records = await _service.getCustomerServices(customerId);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<ServiceRecordModel?> createServiceRecord(Map<String, dynamic> payload) async {
    try {
      final record = await _service.createServiceRecord(payload);
      records.insert(0, record);
      notifyListeners();
      return record;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return null;
    }
  }
}
