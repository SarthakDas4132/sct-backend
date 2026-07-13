import 'package:file_picker/file_picker.dart';
import 'package:http/http.dart' as http;

import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/customer_product_model.dart';
import '../models/warranty_claim_model.dart';
import '../models/warranty_detail_model.dart';
import '../models/warranty_document_model.dart';
import '../models/warranty_expiry_model.dart';
import '../models/warranty_model.dart';

class WarrantyService {
  final ApiService _api = ApiService();

  Future<List<WarrantyModel>> getCustomerWarranties(int customerId) async {
    final data = await _api.get(ApiConstants.customerWarranties(customerId));
    return (data as List).map((e) => WarrantyModel.fromJson(e)).toList();
  }

  Future<List<WarrantyModel>> getAllWarranties() async {
    final data = await _api.get(ApiConstants.warranties);
    return (data as List).map((e) => WarrantyModel.fromJson(e)).toList();
  }

  Future<List<WarrantyExpiryModel>> getExpiringSoon({int days = 30}) async {
    final data = await _api.get('${ApiConstants.expiringWarranties}?days=$days');
    return (data as List).map((e) => WarrantyExpiryModel.fromJson(e)).toList();
  }

  Future<WarrantyDetailModel> getWarrantyDetail(int warrantyId) async {
    final data = await _api.get(ApiConstants.warrantyById(warrantyId));
    return WarrantyDetailModel.fromJson(data);
  }

  Future<List<WarrantyClaimModel>> getWarrantyClaims(int warrantyId) async {
    final data = await _api.get(ApiConstants.warrantyClaims(warrantyId));
    return (data as List).map((e) => WarrantyClaimModel.fromJson(e)).toList();
  }

  Future<WarrantyClaimModel> createWarrantyClaim(int warrantyId, String issueDescription, {String? remarks}) async {
    final data = await _api.post(ApiConstants.warrantyClaims(warrantyId), {
      'issue_description': issueDescription,
      if (remarks != null && remarks.trim().isNotEmpty) 'remarks': remarks.trim(),
    });
    return WarrantyClaimModel.fromJson(data);
  }

  Future<WarrantyClaimModel> updateWarrantyClaimStatus(int claimId, String status, {String? remarks}) async {
    final data = await _api.patch('${ApiConstants.warrantyClaimById}/$claimId', {
      'status': status,
      if (remarks != null && remarks.trim().isNotEmpty) 'remarks': remarks.trim(),
    });
    return WarrantyClaimModel.fromJson(data);
  }

  Future<List<WarrantyDocumentModel>> getWarrantyDocuments(int warrantyId) async {
    final data = await _api.get(ApiConstants.warrantyDocuments(warrantyId));
    return (data as List).map((e) => WarrantyDocumentModel.fromJson(e)).toList();
  }

  Future<List<WarrantyDocumentModel>> uploadWarrantyDocuments(
    int warrantyId,
    List<PlatformFile> files, {
    required String documentType,
  }) async {
    final multipartFiles = await Future.wait(files.map((file) => _toMultipart(file, 'files')));
    final data = await _api.postMultipart(
      ApiConstants.warrantyDocuments(warrantyId),
      fields: {'document_type': documentType},
      files: multipartFiles,
    );
    return (data as List).map((e) => WarrantyDocumentModel.fromJson(e)).toList();
  }

  Future<List<CustomerProductModel>> getCustomerProducts({int? customerId, int? productId}) async {
    final query = <String>[];
    if (customerId != null) query.add('customer_id=$customerId');
    if (productId != null) query.add('product_id=$productId');
    final suffix = query.isEmpty ? '' : '?${query.join('&')}';
    final data = await _api.get('${ApiConstants.customerProducts}$suffix');
    return (data as List).map((e) => CustomerProductModel.fromJson(e)).toList();
  }

  Future<CustomerProductModel> createCustomerProduct(Map<String, dynamic> payload) async {
    final data = await _api.post(ApiConstants.customerProducts, payload);
    return CustomerProductModel.fromJson(data);
  }

  Future<CustomerProductModel> getCustomerProduct(int customerProductId) async {
    final data = await _api.get(ApiConstants.customerProductById(customerProductId));
    return CustomerProductModel.fromJson(data);
  }

  Future<CustomerProductModel> updateCustomerProduct(int customerProductId, Map<String, dynamic> payload) async {
    final data = await _api.patch(ApiConstants.customerProductById(customerProductId), payload);
    return CustomerProductModel.fromJson(data);
  }

  Future<http.MultipartFile> _toMultipart(PlatformFile file, String fieldName) async {
    if (file.bytes != null) {
      return http.MultipartFile.fromBytes(fieldName, file.bytes!, filename: file.name);
    }
    if (file.path == null) {
      throw Exception('Unable to read selected file ${file.name}');
    }
    return http.MultipartFile.fromPath(fieldName, file.path!, filename: file.name);
  }
}
