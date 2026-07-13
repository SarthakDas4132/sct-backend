import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/product_model.dart';

/// Handles all API calls for Products
/// Backend: GET/POST/PUT/DELETE /products
class ProductService {
  final ApiService _api = ApiService();

  /// GET /products → list all products
  Future<List<ProductModel>> getProducts() async {
    final data = await _api.get(ApiConstants.products);
    return (data as List).map((e) => ProductModel.fromJson(e)).toList();
  }

  /// GET /products/{id} → get single product
  Future<ProductModel> getProduct(int id) async {
    final data = await _api.get(ApiConstants.productById(id));
    return ProductModel.fromJson(data);
  }

  /// POST /products → create product
  /// Required: name, current_stock, purchase_price, selling_price
  Future<ProductModel> createProduct(Map<String, dynamic> payload) async {
    final data = await _api.post(ApiConstants.products, payload);
    return ProductModel.fromJson(data);
  }

  /// PUT /products/{id} → update product (partial update supported)
  Future<ProductModel> updateProduct(int id, Map<String, dynamic> payload) async {
    final data = await _api.put(ApiConstants.productById(id), payload);
    return ProductModel.fromJson(data);
  }

  /// DELETE /products/{id} → soft delete (sets is_active=false)
  Future<ProductModel> deleteProduct(int id) async {
    final data = await _api.delete(ApiConstants.productById(id));
    return ProductModel.fromJson(data);
  }
}
