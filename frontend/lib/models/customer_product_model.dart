class CustomerProductModel {
  final int id;
  final int customerId;
  final int productId;
  final int? billId;
  final String? serialNumber;
  final String? engineNumber;
  final String? chassisNumber;
  final DateTime purchaseDate;

  CustomerProductModel({
    required this.id,
    required this.customerId,
    required this.productId,
    required this.billId,
    required this.serialNumber,
    required this.engineNumber,
    required this.chassisNumber,
    required this.purchaseDate,
  });

  factory CustomerProductModel.fromJson(Map<String, dynamic> json) => CustomerProductModel(
        id: json['id'],
        customerId: json['customer_id'],
        productId: json['product_id'],
        billId: json['bill_id'],
        serialNumber: json['serial_number'],
        engineNumber: json['engine_number'],
        chassisNumber: json['chassis_number'],
        purchaseDate: DateTime.parse(json['purchase_date']),
      );
}
