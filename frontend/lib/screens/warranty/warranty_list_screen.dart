import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import '../../providers/warranty_provider.dart';
import 'warranty_detail_screen.dart';

class WarrantyListScreen extends StatefulWidget {
  final int customerId;
  final String customerName;

  const WarrantyListScreen({super.key, required this.customerId, required this.customerName});

  @override
  State<WarrantyListScreen> createState() => _WarrantyListScreenState();
}

class _WarrantyListScreenState extends State<WarrantyListScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<WarrantyProvider>().fetchCustomerWarranties(widget.customerId));
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<WarrantyProvider>();
    final dateFmt = DateFormat('dd MMM yyyy');

    return Scaffold(
      appBar: AppBar(
        title: Text('Warranties - ${widget.customerName}'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<WarrantyProvider>().fetchCustomerWarranties(widget.customerId),
          ),
        ],
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : provider.warranties.isEmpty
                  ? const Center(child: Text('No warranty records found'))
                  : RefreshIndicator(
                      onRefresh: () => context.read<WarrantyProvider>().fetchCustomerWarranties(widget.customerId),
                      child: ListView.builder(
                        padding: const EdgeInsets.all(12),
                        itemCount: provider.warranties.length,
                        itemBuilder: (_, i) {
                          final w = provider.warranties[i];
                          final color = w.isActive ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B);
                          return Card(
                            child: ListTile(
                              leading: Icon(Icons.verified_user, color: color),
                              title: Text('Product #${w.productId}', style: const TextStyle(fontWeight: FontWeight.bold)),
                              subtitle: Text('Expires ${dateFmt.format(w.expiryDate)}'),
                              trailing: Text(w.status, style: TextStyle(color: color, fontWeight: FontWeight.bold)),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(builder: (_) => WarrantyDetailScreen(warranty: w)),
                              ),
                            ),
                          );
                        },
                      ),
                    ),
    );
  }
}
