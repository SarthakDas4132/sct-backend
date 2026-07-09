import 'package:flutter/material.dart';
import '../models/customer_model.dart';
import '../services/customer_service.dart';

class CustomerProvider extends ChangeNotifier {
  final CustomerService _service = CustomerService();

  List<CustomerModel> customers = [];
  CustomerModel? selectedCustomer;
  CustomerProfileModel? profile;
  bool isLoading = false;
  String? error;

  Future<void> fetchCustomers() async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      customers = await _service.getCustomers();
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchCustomer(int id) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      selectedCustomer = await _service.getCustomer(id);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchProfile(int id) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      profile = await _service.getProfile(id);
      selectedCustomer = profile?.customer;
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<List<CustomerModel>> searchByMobile(String mobile) async {
    if (mobile.trim().length < 2) return customers;
    try {
      return _service.searchByMobile(mobile.trim());
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return [];
    }
  }

  Future<CustomerModel?> createCustomer(Map<String, dynamic> payload) async {
    try {
      final customer = await _service.createCustomer(payload);
      customers.insert(0, customer);
      notifyListeners();
      return customer;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return null;
    }
  }

  Future<bool> updateCustomer(int id, Map<String, dynamic> payload) async {
    try {
      final updated = await _service.updateCustomer(id, payload);
      final index = customers.indexWhere((c) => c.id == id);
      if (index != -1) customers[index] = updated;
      selectedCustomer = updated;
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }
}
