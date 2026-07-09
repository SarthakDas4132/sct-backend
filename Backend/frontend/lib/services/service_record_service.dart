import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/service_record_model.dart';

class ServiceRecordService {
  final ApiService _api = ApiService();

  Future<List<ServiceRecordModel>> getCustomerServices(int customerId) async {
    final data = await _api.get(ApiConstants.customerServices(customerId));
    return (data as List).map((e) => ServiceRecordModel.fromJson(e)).toList();
  }

  Future<ServiceRecordModel> createServiceRecord(Map<String, dynamic> payload) async {
    final data = await _api.post(ApiConstants.services, payload);
    return ServiceRecordModel.fromJson(data);
  }
}
