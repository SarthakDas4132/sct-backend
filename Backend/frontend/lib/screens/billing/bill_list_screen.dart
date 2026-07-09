import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../../providers/bill_provider.dart';
import 'create_bill_screen.dart';
import 'bill_detail_screen.dart';

class BillListScreen extends StatefulWidget {
  const BillListScreen({super.key});

  @override
  State<BillListScreen> createState() => _BillListScreenState();
}

class _BillListScreenState extends State<BillListScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<BillProvider>().fetchBills());
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<BillProvider>();
    final fmt = NumberFormat('#,##0.00');
    final dateFmt = DateFormat('dd MMM yyyy, hh:mm a');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Bills', style: TextStyle(fontWeight: FontWeight.bold)),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<BillProvider>().fetchBills(),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: const Color(0xFF6C63FF),
        onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const CreateBillScreen())),
        child: const Icon(Icons.add, color: Colors.white),
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : provider.bills.isEmpty
                  ? const Center(child: Text('No bills yet. Create one!'))
                  : RefreshIndicator(
                      onRefresh: () => context.read<BillProvider>().fetchBills(),
                      child: ListView.builder(
                        padding: const EdgeInsets.all(12),
                        itemCount: provider.bills.length,
                        itemBuilder: (_, i) {
                          final b = provider.bills[i];
                          return Card(
                            margin: const EdgeInsets.only(bottom: 10),
                            child: ListTile(
                              contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 8),
                              leading: CircleAvatar(
                                backgroundColor: const Color(0xFF6C63FF).withOpacity(0.2),
                                child: const Icon(Icons.receipt, color: Color(0xFF6C63FF)),
                              ),
                              title: Text(b.billNumber, style: const TextStyle(fontWeight: FontWeight.bold)),
                              subtitle: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  if (b.customerName != null) Text(b.customerName!),
                                  Text(dateFmt.format(b.createdAt), style: const TextStyle(color: Colors.grey, fontSize: 12)),
                                ],
                              ),
                              trailing: Text(
                                '₹${fmt.format(b.totalAmount)}',
                                style: const TextStyle(color: Color(0xFF4CAF50), fontWeight: FontWeight.bold, fontSize: 16),
                              ),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(builder: (_) => BillDetailScreen(billId: b.id)),
                              ),
                            ),
                          );
                        },
                      ),
                    ),
    );
  }
}
