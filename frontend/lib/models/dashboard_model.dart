/// Matches backend DashboardSummary schema
/// Matches backend DashboardSummary schema.
class DashboardModel {
  final int totalCustomers;
  final int totalProducts;
  final double currentStockValue;
  final double todaysSales;
  final int lowStockProducts;
  final int activeWarranties;

  DashboardModel({
    required this.totalCustomers,
    required this.totalProducts,
    required this.currentStockValue,
    required this.todaysSales,
    required this.lowStockProducts,
    required this.activeWarranties,
  });

  factory DashboardModel.fromJson(Map<String, dynamic> json) => DashboardModel(
        totalCustomers: _asInt(json['total_customers']),
        totalProducts: _asInt(json['total_products']),
        currentStockValue: _asDouble(json['current_stock_value']),
        todaysSales: _asDouble(json['todays_sales']),
        lowStockProducts: _asInt(json['low_stock_products'] ?? json['low_stock_count']),
        activeWarranties: _asInt(json['active_warranties']),
      );

  static int _asInt(dynamic value) {
    if (value == null) return 0;
    if (value is int) return value;
    if (value is num) return value.toInt();
    return int.tryParse(value.toString()) ?? 0;
  }

  static double _asDouble(dynamic value) {
    if (value == null) return 0;
    if (value is double) return value;
    if (value is num) return value.toDouble();
    return double.tryParse(value.toString()) ?? 0;
  }
}
