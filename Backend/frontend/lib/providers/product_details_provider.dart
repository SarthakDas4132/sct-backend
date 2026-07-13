import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';

import '../models/product_details_model.dart';
import '../models/product_model.dart';
import '../services/product_details_service.dart';

class ProductDetailsProvider extends ChangeNotifier {
  final ProductDetailsService _service = ProductDetailsService();

  ProductDetailsModel? product;
  bool isLoading = false;
  String? error;

  Future<void> fetchProductDetails(int id, {ProductModel? fallbackProduct}) async {
    isLoading = true;
    error = null;
    if (fallbackProduct != null) {
      product = ProductDetailsModel.fromProduct(fallbackProduct);
    }
    notifyListeners();
    try {
      product = await _service.getProductDetails(id);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> addSpecification(int productId, String specKey, String specValue) async {
    try {
      final newSpec = await _service.addProductSpecification(productId, specKey, specValue);
      final current = product;
      if (current != null) {
        product = current.copyWith(specifications: [...current.specifications, newSpec]);
      }
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> uploadImages(int productId, List<PlatformFile> files) async {
    try {
      final newImages = await _service.uploadProductImages(productId, files);
      final current = product;
      if (current != null) {
        product = current.copyWith(images: [...current.images, ...newImages]);
      }
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  void clear() {
    product = null;
    error = null;
    isLoading = false;
    notifyListeners();
  }
}
