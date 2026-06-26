class WarrantyModel {
  final int id;
  final String? warrantyNumber;
  final int customerId;
  final int productId;
  final int? billId;
  final DateTime purchaseDate;
  final DateTime expiryDate;
  final String status;
  final DateTime createdAt;

  WarrantyModel({
    required this.id,
    this.warrantyNumber,
    required this.customerId,
    required this.productId,
    this.billId,
    required this.purchaseDate,
    required this.expiryDate,
    required this.status,
    required this.createdAt,
  });

  factory WarrantyModel.fromJson(Map<String, dynamic> json) => WarrantyModel(
        id: json['id'],
        warrantyNumber: json['warranty_number'],
        customerId: json['customer_id'],
        productId: json['product_id'],
        billId: json['bill_id'],
        purchaseDate: DateTime.parse(json['purchase_date']),
        expiryDate: DateTime.parse(json['expiry_date']),
        status: json['status'],
        createdAt: DateTime.parse(json['created_at']),
      );

  bool get isActive => status == 'active';
}
