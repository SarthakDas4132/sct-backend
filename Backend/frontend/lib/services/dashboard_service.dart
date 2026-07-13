import '../core/api/api_service.dart';
import '../core/constants/api_constants.dart';
import '../models/dashboard_model.dart';

/// Handles API call for Dashboard
/// Backend: GET /dashboard/summary
class DashboardService {
  final ApiService _api = ApiService();

  /// GET /dashboard/summary
  /// Returns: total_products, current_stock_value, todays_sales, low_stock_count
  Future<DashboardModel> getSummary() async {
    final data = await _api.get(ApiConstants.dashboardSummary);
    return DashboardModel.fromJson(data);
  }
}
