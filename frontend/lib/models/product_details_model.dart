import 'product_model.dart';

import 'product_image_model.dart';
import 'product_qr_model.dart';
import 'product_specification_model.dart';

class ProductDetailsModel {
  final int id;
  final String name;
  final String? description;
  final String? category;
  final String? modelNumber;
  final String? horsePower;
  final String? fuelType;
  final String? warrantyPeriod;
  final int currentStock;
  final double purchasePrice;
  final double sellingPrice;
  final bool isActive;
  final DateTime createdAt;
  final DateTime updatedAt;
  final List<ProductImageModel> images;
  final List<ProductSpecificationModel> specifications;
  final ProductQrModel? qr;

  ProductDetailsModel({
    required this.id,
    required this.name,
    required this.description,
    required this.category,
    required this.modelNumber,
    required this.horsePower,
    required this.fuelType,
    required this.warrantyPeriod,
    required this.currentStock,
    required this.purchasePrice,
    required this.sellingPrice,
    required this.isActive,
    required this.createdAt,
    required this.updatedAt,
    required this.images,
    required this.specifications,
    required this.qr,
  });

  factory ProductDetailsModel.fromJson(
    Map<String, dynamic> json, {
    List<ProductImageModel>? images,
    List<ProductSpecificationModel>? specifications,
    ProductQrModel? qr,
  }) =>
      ProductDetailsModel(
        id: json['id'],
        name: json['name'],
        description: json['description'],
        category: json['category'],
        modelNumber: json['model_number'],
        horsePower: json['horse_power'],
        fuelType: json['fuel_type'],
        warrantyPeriod: json['warranty_period'],
        currentStock: json['current_stock'],
        purchasePrice: double.parse(json['purchase_price'].toString()),
        sellingPrice: double.parse(json['selling_price'].toString()),
        isActive: json['is_active'] ?? true,
        createdAt: DateTime.parse(json['created_at']),
        updatedAt: DateTime.parse(json['updated_at']),
        images: images ??
            (json['images'] as List? ?? [])
                .map((e) => ProductImageModel.fromJson(e))
                .toList(),
        specifications: specifications ??
            (json['specifications'] as List? ?? [])
                .map((e) => ProductSpecificationModel.fromJson(e))
                .toList(),
        qr: qr ??
            (json['qr'] == null
                ? null
                : ProductQrModel.fromJson(Map<String, dynamic>.from(json['qr'] as Map))),
      );

  factory ProductDetailsModel.fromProduct(ProductModel product) => ProductDetailsModel(
        id: product.id,
        name: product.name,
        description: null,
        category: null,
        modelNumber: null,
        horsePower: null,
        fuelType: null,
        warrantyPeriod: null,
        currentStock: product.currentStock,
        purchasePrice: product.purchasePrice,
        sellingPrice: product.sellingPrice,
        isActive: product.isActive,
        createdAt: product.createdAt,
        updatedAt: product.updatedAt,
        images: const [],
        specifications: const [],
        qr: null,
      );

  List<String> get featureHighlights {
    final features = <String>[];

    final descriptionText = description?.trim();
    if (descriptionText != null && descriptionText.isNotEmpty) {
      final bulletMatches = descriptionText.split(RegExp(r'[\n\r\u2022]'));
      for (final part in bulletMatches) {
        final trimmed = part.trim();
        if (trimmed.isEmpty) continue;
        final normalized = trimmed
            .replaceFirst(RegExp(r'^(features?|highlights?)\s*:\s*', caseSensitive: false), '')
            .replaceFirst(RegExp(r'^[\-\*\u2713]+\s*'), '')
            .trim();
        if (normalized.isNotEmpty && normalized != descriptionText) {
          features.add(normalized);
        }
      }
    }

    for (final spec in specifications) {
      final key = spec.specKey.toLowerCase();
      if (key.contains('feature') || key.contains('highlight')) {
        features.add(spec.specValue.trim());
      }
    }

    return features.where((value) => value.isNotEmpty).toList();
  }

  ProductDetailsModel copyWith({
    List<ProductImageModel>? images,
    List<ProductSpecificationModel>? specifications,
    ProductQrModel? qr,
  }) {
    return ProductDetailsModel(
      id: id,
      name: name,
      description: description,
      category: category,
      modelNumber: modelNumber,
      horsePower: horsePower,
      fuelType: fuelType,
      warrantyPeriod: warrantyPeriod,
      currentStock: currentStock,
      purchasePrice: purchasePrice,
      sellingPrice: sellingPrice,
      isActive: isActive,
      createdAt: createdAt,
      updatedAt: updatedAt,
      images: images ?? this.images,
      specifications: specifications ?? this.specifications,
      qr: qr ?? this.qr,
    );
  }

  bool get hasQr => qr != null;
}

