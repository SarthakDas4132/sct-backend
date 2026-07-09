import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../models/warranty_expiry_model.dart';
import '../../models/warranty_model.dart';
import '../../providers/warranty_provider.dart';
import 'warranty_detail_screen.dart';

class WarrantyListScreen extends StatefulWidget {
  final int? customerId;
  final String? customerName;

  const WarrantyListScreen({super.key, this.customerId, this.customerName});

  @override
  State<WarrantyListScreen> createState() => _WarrantyListScreenState();
}

class _WarrantyListScreenState extends State<WarrantyListScreen> with SingleTickerProviderStateMixin {
  TabController? _tabController;

  @override
  void initState() {
    super.initState();
    Future.microtask(() {
      final provider = context.read<WarrantyProvider>();
      if (widget.customerId != null) {
        provider.fetchCustomerWarranties(widget.customerId!);
      } else {
        provider.fetchAllWarranties();
        provider.fetchExpiringSoon();
      }
    });
  }

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    _tabController ??= TabController(length: widget.customerId == null ? 2 : 1, vsync: this);
  }

  @override
  void dispose() {
    _tabController?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<WarrantyProvider>();
    final dateFmt = DateFormat('dd MMM yyyy');
    final appBarTitle = widget.customerName == null ? 'Warranties' : 'Warranties - ${widget.customerName}';

    return Scaffold(
      appBar: AppBar(
        title: Text(appBarTitle),
        bottom: widget.customerId == null
            ? TabBar(
                controller: _tabController,
                tabs: const [Tab(text: 'All'), Tab(text: 'Expiring Soon')],
              )
            : null,
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () {
              if (widget.customerId != null) {
                context.read<WarrantyProvider>().fetchCustomerWarranties(widget.customerId!);
              } else {
                context.read<WarrantyProvider>().fetchAllWarranties();
                context.read<WarrantyProvider>().fetchExpiringSoon();
              }
            },
          ),
        ],
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : widget.customerId != null
                  ? _WarrantyList(
                      warranties: provider.warranties,
                      dateFmt: dateFmt,
                      onRefresh: () => context.read<WarrantyProvider>().fetchCustomerWarranties(widget.customerId!),
                    )
                  : TabBarView(
                      controller: _tabController,
                      children: [
                        _WarrantyList(
                          warranties: provider.warranties,
                          dateFmt: dateFmt,
                          onRefresh: () => context.read<WarrantyProvider>().fetchAllWarranties(),
                        ),
                        _ExpiryList(
                          expiringSoon: provider.expiringSoon,
                          dateFmt: dateFmt,
                          onRefresh: () => context.read<WarrantyProvider>().fetchExpiringSoon(),
                        ),
                      ],
                    ),
    );
  }
}

class _WarrantyList extends StatelessWidget {
  final List<WarrantyModel> warranties;
  final DateFormat dateFmt;
  final Future<void> Function() onRefresh;

  const _WarrantyList({required this.warranties, required this.dateFmt, required this.onRefresh});

  @override
  Widget build(BuildContext context) {
    if (warranties.isEmpty) {
      return const Center(child: Text('No warranty records found'));
    }

    return RefreshIndicator(
      onRefresh: onRefresh,
      child: ListView.builder(
        padding: const EdgeInsets.all(12),
        itemCount: warranties.length,
        itemBuilder: (_, index) {
          final w = warranties[index];
          final color = w.isActive ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B);
          return Card(
            child: ListTile(
              leading: Icon(Icons.verified_user, color: color),
              title: Text(w.warrantyNumber ?? 'Warranty #${w.id}', style: const TextStyle(fontWeight: FontWeight.bold)),
              subtitle: Text('Product #${w.productId} • Expires ${dateFmt.format(w.expiryDate)}'),
              trailing: Text(w.status, style: TextStyle(color: color, fontWeight: FontWeight.bold)),
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => WarrantyDetailScreen(warrantyId: w.id)),
              ),
            ),
          );
        },
      ),
    );
  }
}

class _ExpiryList extends StatelessWidget {
  final List<WarrantyExpiryModel> expiringSoon;
  final DateFormat dateFmt;
  final Future<void> Function() onRefresh;

  const _ExpiryList({required this.expiringSoon, required this.dateFmt, required this.onRefresh});

  @override
  Widget build(BuildContext context) {
    if (expiringSoon.isEmpty) {
      return const Center(child: Text('No warranties expiring soon'));
    }

    return RefreshIndicator(
      onRefresh: onRefresh,
      child: ListView.builder(
        padding: const EdgeInsets.all(12),
        itemCount: expiringSoon.length,
        itemBuilder: (_, index) {
          final item = expiringSoon[index];
          return Card(
            child: ListTile(
              leading: const Icon(Icons.warning_amber, color: Color(0xFFFFC107)),
              title: Text(item.warrantyNumber ?? 'Warranty #${item.warrantyId}', style: const TextStyle(fontWeight: FontWeight.bold)),
              subtitle: Text('${item.customerName} • ${item.productName}\nExpires ${dateFmt.format(item.expiryDate)}'),
              trailing: Text('${item.daysRemaining} days left'),
              isThreeLine: true,
              onTap: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => WarrantyDetailScreen(warrantyId: item.warrantyId)),
              ),
            ),
          );
        },
      ),
    );
  }
}
