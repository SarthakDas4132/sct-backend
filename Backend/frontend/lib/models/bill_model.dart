import 'product_model.dart';

/// Matches backend BillRead schema
/// BillItem fields: id, product_id, product_name, quantity, rate, amount
class BillItemModel {
  final int id;
  final int productId;
  final String productName;
  final int quantity;
  final double rate;
  final double amount;

  BillItemModel({
    required this.id,
    required this.productId,
    required this.productName,
    required this.quantity,
    required this.rate,
    required this.amount,
  });

  factory BillItemModel.fromJson(Map<String, dynamic> json) => BillItemModel(
        id: json['id'],
        productId: json['product_id'],
        productName: json['product_name'],
        quantity: json['quantity'],
        rate: double.parse(json['rate'].toString()),
        amount: double.parse(json['amount'].toString()),
      );

  /// Used when creating a bill — POST /bills body items
  Map<String, dynamic> toJson() => {
        'product_id': productId,
        'quantity': quantity,
      };
}

/// Matches backend BillRead schema
class BillModel {
  final int id;
  final String billNumber;
  final int? customerId;
  final String? customerName;
  final double totalAmount;
  final DateTime createdAt;
  final List<BillItemModel> items;

  BillModel({
    required this.id,
    required this.billNumber,
    this.customerId,
    this.customerName,
    required this.totalAmount,
    required this.createdAt,
    required this.items,
  });

  factory BillModel.fromJson(Map<String, dynamic> json) => BillModel(
        id: json['id'],
        billNumber: json['bill_number'],
        customerId: json['customer_id'],
        customerName: json['customer_name'],
        totalAmount: double.parse(json['total_amount'].toString()),
        createdAt: DateTime.parse(json['created_at']),
        // items is null in BillListRead (list endpoint), only present in BillRead (detail endpoint)
        items: (json['items'] as List? ?? [])
            .map((e) => BillItemModel.fromJson(e))
            .toList(),
      );
}
