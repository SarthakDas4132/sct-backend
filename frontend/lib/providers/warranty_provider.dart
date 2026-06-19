import 'package:flutter/material.dart';
import '../models/warranty_model.dart';
import '../services/warranty_service.dart';

class WarrantyProvider extends ChangeNotifier {
  final WarrantyService _service = WarrantyService();

  List<WarrantyModel> warranties = [];
  bool isLoading = false;
  String? error;

  Future<void> fetchCustomerWarranties(int customerId) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      warranties = await _service.getCustomerWarranties(customerId);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }
}
