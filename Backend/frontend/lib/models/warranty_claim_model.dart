class WarrantyClaimModel {
  final int id;
  final int warrantyId;
  final int customerId;
  final int productId;
  final DateTime claimDate;
  final String issueDescription;
  final String status;
  final String? remarks;
  final DateTime createdAt;

  WarrantyClaimModel({
    required this.id,
    required this.warrantyId,
    required this.customerId,
    required this.productId,
    required this.claimDate,
    required this.issueDescription,
    required this.status,
    required this.remarks,
    required this.createdAt,
  });

  factory WarrantyClaimModel.fromJson(Map<String, dynamic> json) => WarrantyClaimModel(
        id: json['id'],
        warrantyId: json['warranty_id'],
        customerId: json['customer_id'],
        productId: json['product_id'],
        claimDate: DateTime.parse(json['claim_date']),
        issueDescription: json['issue_description'],
        status: json['status'],
        remarks: json['remarks'],
        createdAt: DateTime.parse(json['created_at']),
      );
}
