import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/customer_model.dart';
import '../models/customer_qr_model.dart';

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

  Future<CustomerQrModel> getCustomerQr(int id) async {
    final data = await _api.get(ApiConstants.customerQr(id));
    return CustomerQrModel.fromJson(data);
  }

  Future<CustomerQrModel> generateCustomerQr(int id) async {
    final data = await _api.post(ApiConstants.generateCustomerQr(id), {});
    return CustomerQrModel.fromJson(data);
  }

  Future<CustomerProfileModel> getCustomerByQrCode(String qrCode) async {
    final data = await _api.get(ApiConstants.customerByQrCode(Uri.encodeComponent(qrCode)));
    return CustomerProfileModel.fromJson(data);
  }

  Future<CustomerProfileModel> scanCustomerQr(String qrValue) async {
    final data = await _api.post(ApiConstants.scanCustomerQr, {'qr_value': qrValue});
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
