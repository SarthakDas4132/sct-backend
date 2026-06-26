import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../../providers/dashboard_provider.dart';
import '../../providers/stock_provider.dart';
import '../warranty/warranty_list_screen.dart';
import '../qr/qr_scanner_screen.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() {
      context.read<DashboardProvider>().fetchSummary();
      context.read<StockProvider>().fetchLowStock();
    });
  }

  @override
  Widget build(BuildContext context) {
    final dash = context.watch<DashboardProvider>();
    final stock = context.watch<StockProvider>();
    final fmt = NumberFormat('#,##0.00');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Dashboard', style: TextStyle(fontWeight: FontWeight.bold)),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () {
              context.read<DashboardProvider>().fetchSummary();
              context.read<StockProvider>().fetchLowStock();
            },
          ),
        ],
      ),
      body: dash.isLoading
          ? const Center(child: CircularProgressIndicator())
          : dash.error != null
              ? Center(child: Text('Error: ${dash.error}', style: const TextStyle(color: Colors.red)))
              : RefreshIndicator(
                  onRefresh: () async {
                    await context.read<DashboardProvider>().fetchSummary();
                    await context.read<StockProvider>().fetchLowStock();
                  },
                  child: ListView(
                    padding: const EdgeInsets.all(16),
                    children: [
                      const Text('Overview', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 12),
                      GridView.count(
                        crossAxisCount: 2,
                        shrinkWrap: true,
                        physics: const NeverScrollableScrollPhysics(),
                        crossAxisSpacing: 12,
                        mainAxisSpacing: 12,
                        childAspectRatio: 1.08,
                        children: [
                          _StatCard(
                            title: 'Total Products',
                            value: '${dash.summary?.totalProducts ?? 0}',
                            icon: Icons.inventory_2,
                            color: const Color(0xFF6C63FF),
                          ),
                          _StatCard(
                            title: 'Stock Value',
                            value: '₹${fmt.format(dash.summary?.currentStockValue ?? 0)}',
                            icon: Icons.account_balance_wallet,
                            color: const Color(0xFF03DAC6),
                          ),
                          _StatCard(
                            title: "Today's Sales",
                            value: '₹${fmt.format(dash.summary?.todaysSales ?? 0)}',
                            icon: Icons.trending_up,
                            color: const Color(0xFF4CAF50),
                          ),
                          _StatCard(
                            title: 'Low Stock',
                            value: '${dash.summary?.lowStockProducts ?? 0} items',
                            icon: Icons.warning_amber,
                            color: const Color(0xFFFF6B6B),
                          ),
                          _StatCard(
                            title: 'Customers',
                            value: '${dash.summary?.totalCustomers ?? 0}',
                            icon: Icons.people,
                            color: const Color(0xFFFFC857),
                          ),
                          _StatCard(
                            title: 'Active Warranties',
                            value: '${dash.summary?.activeWarranties ?? 0}',
                            icon: Icons.verified_user,
                            color: const Color(0xFFB8F2E6),
                          ),
                        ],
                      ),
                      const SizedBox(height: 20),
                      const Text('Quick Actions', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 12),
                      Row(
                        children: [
                          Expanded(
                            child: _ActionCard(
                              icon: Icons.verified_user,
                              title: 'Warranties',
                              subtitle: 'Open warranty center',
                              color: const Color(0xFF03DAC6),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(builder: (_) => const WarrantyListScreen()),
                              ),
                            ),
                          ),
                          const SizedBox(width: 12),
                          Expanded(
                            child: _ActionCard(
                              icon: Icons.qr_code_scanner,
                              title: 'QR Scan',
                              subtitle: 'Open app scanner',
                              color: const Color(0xFF6C63FF),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(builder: (_) => const QrScannerScreen()),
                              ),
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 24),
                      if (stock.lowStockProducts.isNotEmpty) ...[
                        const Text('Low Stock Alerts', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                        const SizedBox(height: 12),
                        ...stock.lowStockProducts.map((p) => Card(
                              margin: const EdgeInsets.only(bottom: 8),
                              child: ListTile(
                                leading: const Icon(Icons.warning_amber, color: Color(0xFFFF6B6B)),
                                title: Text(p.name),
                                trailing: Container(
                                  padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
                                  decoration: BoxDecoration(
                                    color: const Color(0xFFFF6B6B).withOpacity(0.2),
                                    borderRadius: BorderRadius.circular(20),
                                  ),
                                  child: Text('${p.currentStock} left',
                                      style: const TextStyle(color: Color(0xFFFF6B6B))),
                                ),
                              ),
                            )),
                      ],
                    ],
                  ),
                ),
    );
  }
}

class _StatCard extends StatelessWidget {
  final String title;
  final String value;
  final IconData icon;
  final Color color;

  const _StatCard({required this.title, required this.value, required this.icon, required this.color});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          mainAxisSize: MainAxisSize.min,
          mainAxisAlignment: MainAxisAlignment.spaceBetween,
          children: [
            Icon(icon, color: color, size: 28),
            const SizedBox(height: 10),
            Flexible(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  FittedBox(
                    fit: BoxFit.scaleDown,
                    alignment: Alignment.centerLeft,
                    child: Text(
                      value,
                      style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: color),
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    title,
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: const TextStyle(fontSize: 12, color: Colors.grey),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _ActionCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final Color color;
  final VoidCallback onTap;

  const _ActionCard({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return InkWell(
      borderRadius: BorderRadius.circular(12),
      onTap: onTap,
      child: Card(
        child: Padding(
          padding: const EdgeInsets.all(14),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: color, size: 28),
              const SizedBox(height: 10),
              Text(title, style: const TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 4),
              Text(
                subtitle,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
                style: const TextStyle(fontSize: 12, color: Colors.grey),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
