class WarrantyDocumentModel {
  final int id;
  final int warrantyId;
  final String filePath;
  final String documentType;
  final DateTime uploadedAt;

  WarrantyDocumentModel({
    required this.id,
    required this.warrantyId,
    required this.filePath,
    required this.documentType,
    required this.uploadedAt,
  });

  factory WarrantyDocumentModel.fromJson(Map<String, dynamic> json) => WarrantyDocumentModel(
        id: json['id'],
        warrantyId: json['warranty_id'],
        filePath: json['file_path'],
        documentType: json['document_type'],
        uploadedAt: DateTime.parse(json['uploaded_at']),
      );
}
