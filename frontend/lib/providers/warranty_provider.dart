import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';

import '../models/customer_product_model.dart';
import '../models/warranty_claim_model.dart';
import '../models/warranty_detail_model.dart';
import '../models/warranty_document_model.dart';
import '../models/warranty_expiry_model.dart';
import '../models/warranty_model.dart';
import '../services/warranty_service.dart';

class WarrantyProvider extends ChangeNotifier {
  final WarrantyService _service = WarrantyService();

  List<WarrantyModel> warranties = [];
  List<WarrantyExpiryModel> expiringSoon = [];
  WarrantyDetailModel? selectedWarranty;
  List<WarrantyClaimModel> claims = [];
  List<WarrantyDocumentModel> documents = [];
  List<CustomerProductModel> customerProducts = [];
  bool isLoading = false;
  String? error;

  Future<void> fetchCustomerWarranties(int customerId) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      warranties = await _service.getCustomerWarranties(customerId);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchAllWarranties() async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      warranties = await _service.getAllWarranties();
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchExpiringSoon({int days = 30}) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      expiringSoon = await _service.getExpiringSoon(days: days);
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchWarrantyDetail(int warrantyId) async {
    isLoading = true;
    error = null;
    notifyListeners();
    try {
      selectedWarranty = await _service.getWarrantyDetail(warrantyId);
      claims = selectedWarranty?.claimHistory ?? [];
      documents = selectedWarranty?.documents ?? [];
      if (selectedWarranty?.customerProduct != null) {
        customerProducts = [selectedWarranty!.customerProduct!];
      }
    } catch (e) {
      error = e.toString();
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> createClaim(int warrantyId, String issueDescription, {String? remarks}) async {
    try {
      final claim = await _service.createWarrantyClaim(warrantyId, issueDescription, remarks: remarks);
      claims = [claim, ...claims];
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> updateClaimStatus(int claimId, String status, {String? remarks}) async {
    try {
      final updated = await _service.updateWarrantyClaimStatus(claimId, status, remarks: remarks);
      claims = [
        for (final claim in claims)
          if (claim.id == claimId) updated else claim,
      ];
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> uploadDocuments(int warrantyId, List<PlatformFile> files, {required String documentType}) async {
    try {
      final uploaded = await _service.uploadWarrantyDocuments(
        warrantyId,
        files,
        documentType: documentType,
      );
      documents = [...uploaded, ...documents];
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> refreshCustomerProducts({int? customerId, int? productId}) async {
    try {
      customerProducts = await _service.getCustomerProducts(customerId: customerId, productId: productId);
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> createCustomerProduct(Map<String, dynamic> payload) async {
    try {
      final created = await _service.createCustomerProduct(payload);
      customerProducts = [created, ...customerProducts];
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> updateCustomerProduct(int id, Map<String, dynamic> payload) async {
    try {
      final updated = await _service.updateCustomerProduct(id, payload);
      customerProducts = [
        for (final item in customerProducts)
          if (item.id == id) updated else item,
      ];
      notifyListeners();
      return true;
    } catch (e) {
      error = e.toString();
      notifyListeners();
      return false;
    }
  }
}
