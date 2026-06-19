class ServiceRecordModel {
  final int id;
  final int customerId;
  final int productId;
  final DateTime serviceDate;
  final String? issueDescription;
  final String? remarks;
  final String status;
  final DateTime createdAt;

  ServiceRecordModel({
    required this.id,
    required this.customerId,
    required this.productId,
    required this.serviceDate,
    this.issueDescription,
    this.remarks,
    required this.status,
    required this.createdAt,
  });

  factory ServiceRecordModel.fromJson(Map<String, dynamic> json) => ServiceRecordModel(
        id: json['id'],
        customerId: json['customer_id'],
        productId: json['product_id'],
        serviceDate: DateTime.parse(json['service_date']),
        issueDescription: json['issue_description'],
        remarks: json['remarks'],
        status: json['status'],
        createdAt: DateTime.parse(json['created_at']),
      );

  Map<String, dynamic> toJson() => {
        'customer_id': customerId,
        'product_id': productId,
        'service_date': serviceDate.toIso8601String().split('T').first,
        if (issueDescription != null && issueDescription!.isNotEmpty) 'issue_description': issueDescription,
        if (remarks != null && remarks!.isNotEmpty) 'remarks': remarks,
      };
}
