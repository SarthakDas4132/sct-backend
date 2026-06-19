/// All API endpoint constants mapped to backend routers
class ApiConstants {
  static const String baseUrl = 'http://10.129.23.26:8000';

  // Products → /products (products.py router)
  static const String products = '/products';
  static String productById(int id) => '/products/$id';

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

  static const String services = '/services';

  static const String dashboardSummary = '/dashboard/summary';
}
