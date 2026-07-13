class WarrantyExpiryModel {
  final int warrantyId;
  final String? warrantyNumber;
  final String customerName;
  final String productName;
  final DateTime expiryDate;
  final int daysRemaining;

  WarrantyExpiryModel({
    required this.warrantyId,
    required this.warrantyNumber,
    required this.customerName,
    required this.productName,
    required this.expiryDate,
    required this.daysRemaining,
  });

  factory WarrantyExpiryModel.fromJson(Map<String, dynamic> json) => WarrantyExpiryModel(
        warrantyId: json['warranty_id'],
        warrantyNumber: json['warranty_number'],
        customerName: json['customer_name'],
        productName: json['product_name'],
        expiryDate: DateTime.parse(json['expiry_date']),
        daysRemaining: json['days_remaining'],
      );
}
