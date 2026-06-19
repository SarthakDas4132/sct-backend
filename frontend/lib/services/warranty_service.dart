import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/warranty_model.dart';

class WarrantyService {
  final ApiService _api = ApiService();

  Future<List<WarrantyModel>> getCustomerWarranties(int customerId) async {
    final data = await _api.get(ApiConstants.customerWarranties(customerId));
    return (data as List).map((e) => WarrantyModel.fromJson(e)).toList();
  }
}
