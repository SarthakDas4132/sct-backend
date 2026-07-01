import 'package:flutter/foundation.dart';

/// All API endpoint constants mapped to backend routers.
class ApiConstants {
  static String get baseUrl {
    const apiBaseUrl = String.fromEnvironment('API_BASE_URL');
    if (apiBaseUrl.isNotEmpty) return apiBaseUrl;

    if (kIsWeb) {
      return 'http://localhost:8000';
    }

    switch (defaultTargetPlatform) {
      case TargetPlatform.android:
        return 'http://10.194.236.26:8000';
      case TargetPlatform.iOS:
      case TargetPlatform.macOS:
      case TargetPlatform.linux:
      case TargetPlatform.windows:
      case TargetPlatform.fuchsia:
        return 'http://localhost:8000';
    }
  }

  // Products → /products (products.py router)
  static const String products = '/products';
  static String productById(int id) => '/products/$id';
  static String productImages(int id) => '/products/$id/images';
  static String productSpecifications(int id) => '/products/$id/specifications';
  static String productQr(int id) => '/products/$id/qr';
  static String generateProductQr(int id) => '/products/$id/generate-qr';
  static const String scanProductQr = '/products/scan-qr';
  static String productByQrCode(String qrCode) => '/products/by-qr/$qrCode';

  // Stock → /stock (stock.py router)
  static const String addStock = '/stock/add';
  static const String lowStock = '/stock/low';

  // Bills → /bills (bills.py router)
  static const String bills = '/bills';
  static String billById(int id) => '/bills/$id';
  static String invoiceById(int id) => '/bills/$id/invoice';

  // Dashboard → /dashboard (dashboard.py router)
  static const String customers = '/customers';
  static String customerById(int id) => '/customers/$id';
  static String customerProfile(int id) => '/customers/$id/profile';
  static String customerSearch(String mobile) => '/customers/search?mobile=$mobile';
  static String customerWarranties(int id) => '/customers/$id/warranties';
  static String customerServices(int id) => '/customers/$id/services';
  static String customerQr(int id) => '/customers/$id/qr';
  static String generateCustomerQr(int id) => '/customers/$id/generate-qr';
  static const String scanCustomerQr = '/customers/scan-qr';
  static String customerByQrCode(String qrCode) => '/customers/by-qr/$qrCode';

  static const String services = '/services';

  static const String dashboardSummary = '/dashboard/summary';

  // Warranties → /warranties
  static const String warranties = '/warranties';
  static String warrantyById(int id) => '/warranties/$id';
  static String warrantyClaims(int id) => '/warranties/$id/claims';
  static String warrantyDocuments(int id) => '/warranties/$id/documents';
  static const String warrantyClaimById = '/warranties/claims';
  static const String customerProducts = '/warranties/customer-products';
  static String customerProductById(int id) => '/warranties/customer-products/$id';
  static const String expiringWarranties = '/warranties/expiring-soon';
}
