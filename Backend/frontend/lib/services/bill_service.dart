import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/bill_model.dart';

/// Handles all API calls for Billing
/// Backend: GET/POST /bills, GET /bills/{id}, GET /bills/{id}/invoice
class BillService {
  final ApiService _api = ApiService();

  /// GET /bills → list all bills (returns BillListRead — no items)
  Future<List<BillModel>> getBills() async {
    final data = await _api.get(ApiConstants.bills);
    return (data as List).map((e) => BillModel.fromJson(e)).toList();
  }

  /// GET /bills/{id} → get bill with full items list
  Future<BillModel> getBill(int id) async {
    final data = await _api.get(ApiConstants.billById(id));
    return BillModel.fromJson(data);
  }

  /// POST /bills → create a new bill
  /// Required body: { customer_id, customer_name?: string, items: [{ product_id, quantity }] }
  Future<BillModel> createBill(int customerId, String? customerName, List<Map<String, dynamic>> items) async {
    final data = await _api.post(ApiConstants.bills, {
      'customer_id': customerId,
      if (customerName != null) 'customer_name': customerName,
      'items': items,
    });
    return BillModel.fromJson(data['bill']);
  }

  /// GET /bills/{id}/invoice → download PDF invoice as bytes
  Future<List<int>> downloadInvoice(int id) async {
    return _api.getBytes(ApiConstants.invoiceById(id));
  }
}
