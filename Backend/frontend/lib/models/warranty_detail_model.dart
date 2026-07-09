import 'customer_product_model.dart';
import 'warranty_claim_model.dart';
import 'warranty_document_model.dart';
import 'warranty_model.dart';
import 'service_record_model.dart';

class WarrantyDetailModel {
  final WarrantyModel warranty;
  final String customerName;
  final String productName;
  final List<ServiceRecordModel> serviceRecords;
  final List<WarrantyClaimModel> claimHistory;
  final List<WarrantyDocumentModel> documents;
  final CustomerProductModel? customerProduct;

  WarrantyDetailModel({
    required this.warranty,
    required this.customerName,
    required this.productName,
    required this.serviceRecords,
    required this.claimHistory,
    required this.documents,
    required this.customerProduct,
  });

  factory WarrantyDetailModel.fromJson(Map<String, dynamic> json) => WarrantyDetailModel(
        warranty: WarrantyModel.fromJson(json),
        customerName: json['customer_name'],
        productName: json['product_name'],
        serviceRecords: (json['service_records'] as List? ?? [])
            .map((e) => ServiceRecordModel.fromJson(e))
            .toList(),
        claimHistory: (json['claim_history'] as List? ?? [])
            .map((e) => WarrantyClaimModel.fromJson(e))
            .toList(),
        documents: (json['documents'] as List? ?? [])
            .map((e) => WarrantyDocumentModel.fromJson(e))
            .toList(),
        customerProduct: json['customer_product'] == null
            ? null
            : CustomerProductModel.fromJson(json['customer_product']),
      );
}
