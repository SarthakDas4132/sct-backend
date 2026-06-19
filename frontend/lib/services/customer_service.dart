import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/customer_model.dart';

class CustomerService {
  final ApiService _api = ApiService();

  Future<List<CustomerModel>> getCustomers() async {
    final data = await _api.get(ApiConstants.customers);
    return (data as List).map((e) => CustomerModel.fromJson(e)).toList();
  }

  Future<CustomerModel> getCustomer(int id) async {
    final data = await _api.get(ApiConstants.customerById(id));
    return CustomerModel.fromJson(data);
  }

  Future<CustomerProfileModel> getProfile(int id) async {
    final data = await _api.get(ApiConstants.customerProfile(id));
    return CustomerProfileModel.fromJson(data);
  }

  Future<List<CustomerModel>> searchByMobile(String mobile) async {
    final data = await _api.get(ApiConstants.customerSearch(Uri.encodeQueryComponent(mobile)));
    return (data as List).map((e) => CustomerModel.fromJson(e)).toList();
  }

  Future<CustomerModel> createCustomer(Map<String, dynamic> payload) async {
    final data = await _api.post(ApiConstants.customers, payload);
    return CustomerModel.fromJson(data);
  }

  Future<CustomerModel> updateCustomer(int id, Map<String, dynamic> payload) async {
    final data = await _api.put(ApiConstants.customerById(id), payload);
    return CustomerModel.fromJson(data);
  }
}
