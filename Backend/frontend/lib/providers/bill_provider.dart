import 'package:flutter/material.dart';
import '../../models/bill_model.dart';
import '../../services/bill_service.dart';

/// State management for Billing
/// Used by: BillListScreen, CreateBillScreen, BillDetailScreen
class BillProvider extends ChangeNotifier {
  final BillService _service = BillService();

  List<BillModel> bills = [];
  BillModel? selectedBill;
  bool isLoading = false;
  String? error;

  Future<void> fetchBills() async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      bills = await _service.getBills();
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchBill(int id) async {
    isLoading = true;
    notifyListeners();
    try {
      selectedBill = await _service.getBill(id);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  /// Creates bill and returns the new BillModel or null on failure
  Future<BillModel?> createBill(int customerId, String? customerName, List<Map<String, dynamic>> items) async {
    try {
      final bill = await _service.createBill(customerId, customerName, items);
      bills.insert(0, bill);
      notifyListeners();
      return bill;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return null;
    }
  }

  Future<List<int>?> downloadInvoice(int id) async {
    try {
      return await _service.downloadInvoice(id);
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return null;
    }
  }
}
