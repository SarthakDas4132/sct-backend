/// Matches backend ProductRead schema
/// Fields: id, name, current_stock, purchase_price, selling_price, is_active, created_at, updated_at
class ProductModel {
  final int id;
  final String name;
  final int currentStock;
  final double purchasePrice;
  final double sellingPrice;
  final bool isActive;
  final DateTime createdAt;
  final DateTime updatedAt;

  ProductModel({
    required this.id,
    required this.name,
    required this.currentStock,
    required this.purchasePrice,
    required this.sellingPrice,
    required this.isActive,
    required this.createdAt,
    required this.updatedAt,
  });

  factory ProductModel.fromJson(Map<String, dynamic> json) => ProductModel(
        id: json['id'],
        name: json['name'],
        currentStock: json['current_stock'],
        purchasePrice: double.parse(json['purchase_price'].toString()),
        sellingPrice: double.parse(json['selling_price'].toString()),
        isActive: json['is_active'],
        createdAt: DateTime.parse(json['created_at']),
        updatedAt: DateTime.parse(json['updated_at']),
      );

  Map<String, dynamic> toJson() => {
        'name': name,
        'current_stock': currentStock,
        'purchase_price': purchasePrice,
        'selling_price': sellingPrice,
        'is_active': isActive,
      };

  @override
  bool operator ==(Object other) => identical(this, other) || (other is ProductModel && other.id == id);

  @override
  int get hashCode => id.hashCode;
}
