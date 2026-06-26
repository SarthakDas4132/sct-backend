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

  Future<ProductModel?> createProduct(Map<String, dynamic> payload) async {
    try {
      error = null;
      final product = await _service.createProduct(payload);
      products.add(product);
      notifyListeners();
      return product;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return null;
    }
  }

  Future<bool> updateProduct(int id, Map<String, dynamic> payload) async {
    try {
      error = null;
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
      error = null;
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

  Future<bool> toggleProductStatus(int id, bool isActive) async {
    try {
      error = null;
      final updated = await _service.updateProduct(id, {'is_active': isActive});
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
}
