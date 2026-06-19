import 'package:flutter/material.dart';
import '../../models/product_model.dart';
import '../../services/stock_service.dart';

/// State management for Stock
/// Used by: StockScreen, LowStockScreen
class StockProvider extends ChangeNotifier {
  final StockService _service = StockService();

  List<ProductModel> lowStockProducts = [];
  int lowStockCount = 0;
  bool isLoading = false;
  String? error;

  Future<void> fetchLowStock() async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      final result = await _service.getLowStock();
      lowStockProducts = result['products'];
      lowStockCount = result['count'];
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> addStock(int productId, int quantity) async {
    try {
      await _service.addStock(productId, quantity);
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }
}
