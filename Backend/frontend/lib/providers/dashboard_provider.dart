import 'package:flutter/material.dart';
import '../../models/dashboard_model.dart';
import '../../services/dashboard_service.dart';

/// State management for Dashboard
/// Used by: DashboardScreen
class DashboardProvider extends ChangeNotifier {
  final DashboardService _service = DashboardService();

  DashboardModel? summary;
  bool isLoading = false;
  String? error;

  Future<void> fetchSummary() async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      summary = await _service.getSummary();
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }
}
