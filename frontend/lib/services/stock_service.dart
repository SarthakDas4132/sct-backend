import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/product_model.dart';

/// Handles all API calls for Stock
/// Backend: POST /stock/add, GET /stock/low
class StockService {
  final ApiService _api = ApiService();

  /// POST /stock/add → add stock to a product
  /// Required body: { product_id: int, quantity: int }
  Future<ProductModel> addStock(int productId, int quantity) async {
    final data = await _api.post(ApiConstants.addStock, {
      'product_id': productId,
      'quantity': quantity,
    });
    return ProductModel.fromJson(data['product']);
  }

  /// GET /stock/low → get products below low stock threshold (default: 10)
  /// Returns: { count: int, products: List<ProductModel> }
  Future<Map<String, dynamic>> getLowStock() async {
    final data = await _api.get(ApiConstants.lowStock);
    return {
      'count': data['count'],
      'products': (data['products'] as List)
          .map((e) => ProductModel.fromJson(e))
          .toList(),
    };
  }
}
