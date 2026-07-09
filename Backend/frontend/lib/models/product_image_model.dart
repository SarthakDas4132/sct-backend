import '../core/constants/api_constants.dart';

class ProductImageModel {
  final int id;
  final int productId;
  final String imageUrl;
  final bool isPrimary;
  final DateTime createdAt;

  ProductImageModel({
    required this.id,
    required this.productId,
    required this.imageUrl,
    required this.isPrimary,
    required this.createdAt,
  });

  factory ProductImageModel.fromJson(Map<String, dynamic> json) => ProductImageModel(
        id: json['id'],
        productId: json['product_id'],
        imageUrl: json['image_url'],
        isPrimary: json['is_primary'] ?? false,
        createdAt: DateTime.parse(json['created_at']),
      );

  String get resolvedUrl {
    if (imageUrl.startsWith('http://') || imageUrl.startsWith('https://')) {
      return imageUrl;
    }
    return '${ApiConstants.baseUrl}$imageUrl';
  }
}
