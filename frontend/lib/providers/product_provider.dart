import 'package:flutter/material.dart';
import '../../models/product_model.dart';
import '../../services/product_service.dart';

/// State management for Products
/// Used by: ProductListScreen, AddProductScreen, EditProductScreen
class ProductProvider extends ChangeNotifier {
  final ProductService _service = ProductService();

  List<ProductModel> products = [];
  bool isLoading = false;
  String? error;

  Future<void> fetchProducts() async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      products = await _service.getProducts();
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> createProduct(Map<String, dynamic> payload) async {
    try {
      final product = await _service.createProduct(payload);
      products.add(product);
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> updateProduct(int id, Map<String, dynamic> payload) async {
    try {
      final updated = await _service.updateProduct(id, payload);
      final index = products.indexWhere((p) => p.id == id);
      if (index != -1) products[index] = updated;
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> deleteProduct(int id) async {
    try {
      await _service.deleteProduct(id);
      products.removeWhere((p) => p.id == id);
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }
}
