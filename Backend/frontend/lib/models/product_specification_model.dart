class ProductSpecificationModel {
  final int id;
  final int productId;
  final String specKey;
  final String specValue;

  ProductSpecificationModel({
    required this.id,
    required this.productId,
    required this.specKey,
    required this.specValue,
  });

  factory ProductSpecificationModel.fromJson(Map<String, dynamic> json) => ProductSpecificationModel(
        id: json['id'],
        productId: json['product_id'],
        specKey: json['spec_key'],
        specValue: json['spec_value'],
      );
}
