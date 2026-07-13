import 'dart:convert';
import 'dart:typed_data';

class CustomerQrModel {
  final int id;
  final int customerId;
  final String qrCode;
  final String qrImage;
  final DateTime createdAt;

  CustomerQrModel({
    required this.id,
    required this.customerId,
    required this.qrCode,
    required this.qrImage,
    required this.createdAt,
  });

  factory CustomerQrModel.fromJson(Map<String, dynamic> json) => CustomerQrModel(
        id: json['id'],
        customerId: json['customer_id'],
        qrCode: json['qr_code'],
        qrImage: json['qr_image'],
        createdAt: DateTime.parse(json['created_at']),
      );

  String get displayImageDataUrl => qrImage.startsWith('data:image') ? qrImage : 'data:image/png;base64,$qrImage';

  Uint8List get bytes {
    final base64Part = displayImageDataUrl.contains(',') ? displayImageDataUrl.split(',').last : displayImageDataUrl;
    return base64Decode(base64Part);
  }
}

