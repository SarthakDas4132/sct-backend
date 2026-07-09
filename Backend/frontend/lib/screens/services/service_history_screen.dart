import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import '../../providers/service_record_provider.dart';
import 'service_detail_screen.dart';

class ServiceHistoryScreen extends StatefulWidget {
  final int customerId;
  final String customerName;

  const ServiceHistoryScreen({super.key, required this.customerId, required this.customerName});

  @override
  State<ServiceHistoryScreen> createState() => _ServiceHistoryScreenState();
}

class _ServiceHistoryScreenState extends State<ServiceHistoryScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<ServiceRecordProvider>().fetchCustomerServices(widget.customerId));
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<ServiceRecordProvider>();
    final dateFmt = DateFormat('dd MMM yyyy');

    return Scaffold(
      appBar: AppBar(
        title: Text('Services - ${widget.customerName}'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<ServiceRecordProvider>().fetchCustomerServices(widget.customerId),
          ),
        ],
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : provider.records.isEmpty
                  ? const Center(child: Text('No service records found'))
                  : RefreshIndicator(
                      onRefresh: () => context.read<ServiceRecordProvider>().fetchCustomerServices(widget.customerId),
                      child: ListView.builder(
                        padding: const EdgeInsets.all(12),
                        itemCount: provider.records.length,
                        itemBuilder: (_, i) {
                          final r = provider.records[i];
                          return Card(
                            child: ListTile(
                              leading: const Icon(Icons.build, color: Color(0xFF03DAC6)),
                              title: Text(r.issueDescription ?? 'Service Record',
                                  style: const TextStyle(fontWeight: FontWeight.bold)),
                              subtitle: Text('Product #${r.productId} | ${dateFmt.format(r.serviceDate)}'),
                              trailing: const Icon(Icons.chevron_right),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(builder: (_) => ServiceDetailScreen(record: r)),
                              ),
                            ),
                          );
                        },
                      ),
                    ),
    );
  }
}
