import 'package:file_picker/file_picker.dart';
import 'package:http/http.dart' as http;

import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/product_details_model.dart';
import '../models/product_image_model.dart';
import '../models/product_qr_model.dart';
import '../models/product_specification_model.dart';

class ProductDetailsService {
  final ApiService _api = ApiService();

  Future<ProductDetailsModel> getProductDetails(int id) async {
    final detailData = await _api.get(ApiConstants.productById(id));
    final images = await _safeFetchImages(id);
    final specifications = await _safeFetchSpecifications(id);

    return ProductDetailsModel.fromJson(
      detailData,
      images: images,
      specifications: specifications,
    );
  }

  Future<ProductQrModel> getProductQr(int id) async {
    final data = await _api.get(ApiConstants.productQr(id));
    return ProductQrModel.fromJson(data);
  }

  Future<ProductQrModel> generateProductQr(int id) async {
    final data = await _api.post(ApiConstants.generateProductQr(id), {});
    return ProductQrModel.fromJson(data);
  }

  Future<ProductDetailsModel> getProductByQrCode(String qrCode) async {
    final data = await _api.get(ApiConstants.productByQrCode(Uri.encodeComponent(qrCode)));
    return ProductDetailsModel.fromJson(data);
  }

  Future<ProductDetailsModel> scanProductQr(String qrValue) async {
    final data = await _api.post(ApiConstants.scanProductQr, {'qr_value': qrValue});
    return ProductDetailsModel.fromJson(data);
  }

  Future<List<ProductImageModel>> uploadProductImages(
    int id,
    List<PlatformFile> files, {
    bool isPrimary = false,
  }) async {
    final multipartFiles = await Future.wait(files.map((file) => _toMultipart(file, 'files')));
    final data = await _api.postMultipart(
      ApiConstants.productImages(id),
      fields: {'is_primary': isPrimary.toString()},
      files: multipartFiles,
    );
    return (data as List).map((e) => ProductImageModel.fromJson(e)).toList();
  }

  Future<ProductSpecificationModel> addProductSpecification(
    int id,
    String specKey,
    String specValue,
  ) async {
    final data = await _api.post(ApiConstants.productSpecifications(id), {
      'spec_key': specKey,
      'spec_value': specValue,
    });
    return ProductSpecificationModel.fromJson(data);
  }

  Future<List<ProductImageModel>> _safeFetchImages(int id) async {
    try {
      final data = await _api.get(ApiConstants.productImages(id));
      return (data as List).map((e) => ProductImageModel.fromJson(e)).toList();
    } catch (_) {
      return [];
    }
  }

  Future<List<ProductSpecificationModel>> _safeFetchSpecifications(int id) async {
    try {
      final data = await _api.get(ApiConstants.productSpecifications(id));
      return (data as List).map((e) => ProductSpecificationModel.fromJson(e)).toList();
    } catch (_) {
      return [];
    }
  }

  Future<http.MultipartFile> _toMultipart(PlatformFile file, String fieldName) async {
    if (file.bytes != null) {
      return http.MultipartFile.fromBytes(
        fieldName,
        file.bytes!,
        filename: file.name,
      );
    }
    final path = file.path;
    if (path == null) {
      throw Exception('Unable to read selected file ${file.name}');
    }
    return http.MultipartFile.fromPath(fieldName, path, filename: file.name);
  }
}
