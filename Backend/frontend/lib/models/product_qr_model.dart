import 'dart:convert';
import 'dart:typed_data';

class ProductQrModel {
  final int id;
  final int productId;
  final String qrCode;
  final String qrImage;
  final DateTime createdAt;

  ProductQrModel({
    required this.id,
    required this.productId,
    required this.qrCode,
    required this.qrImage,
    required this.createdAt,
  });

  factory ProductQrModel.fromJson(Map<String, dynamic> json) => ProductQrModel(
        id: json['id'],
        productId: json['product_id'],
        qrCode: json['qr_code'],
        qrImage: json['qr_image'],
        createdAt: DateTime.parse(json['created_at']),
      );

  String get displayImageDataUrl => qrImage.startsWith('data:image') ? qrImage : 'data:image/png;base64,$qrImage';

  Uint8List get bytes {
    final dataUrl = displayImageDataUrl;
    final base64Part = dataUrl.contains(',') ? dataUrl.split(',').last : dataUrl;
    return base64Decode(base64Part);
  }
}

