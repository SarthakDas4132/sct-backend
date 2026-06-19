import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../../providers/bill_provider.dart';
import '../customers/customer_profile_screen.dart';
import '../invoice/invoice_screen.dart';

class BillDetailScreen extends StatefulWidget {
  final int billId;
  const BillDetailScreen({super.key, required this.billId});

  @override
  State<BillDetailScreen> createState() => _BillDetailScreenState();
}

class _BillDetailScreenState extends State<BillDetailScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<BillProvider>().fetchBill(widget.billId));
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<BillProvider>();
    final bill = provider.selectedBill;
    final fmt = NumberFormat('#,##0.00');
    final dateFmt = DateFormat('dd MMM yyyy, hh:mm a');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Bill Detail'),
        actions: [
          IconButton(
            icon: const Icon(Icons.picture_as_pdf),
            tooltip: 'View Invoice',
            onPressed: bill == null
                ? null
                : () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => InvoiceScreen(billId: bill.id, billNumber: bill.billNumber),
                      ),
                    ),
          ),
        ],
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : bill == null
              ? const Center(child: Text('Bill not found'))
              : SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Row(
                                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                children: [
                                  Text(bill.billNumber,
                                      style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold, color: Color(0xFF6C63FF))),
                                  Text('₹${fmt.format(bill.totalAmount)}',
                                      style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold, color: Color(0xFF4CAF50))),
                                ],
                              ),
                              const SizedBox(height: 8),
                              if (bill.customerName != null)
                                Row(
                                  children: [
                                    Expanded(
                                      child: Text('Customer: ${bill.customerName}', style: const TextStyle(color: Colors.grey)),
                                    ),
                                    if (bill.customerId != null)
                                      TextButton.icon(
                                        onPressed: () => Navigator.push(
                                          context,
                                          MaterialPageRoute(
                                            builder: (_) => CustomerProfileScreen(customerId: bill.customerId!),
                                          ),
                                        ),
                                        icon: const Icon(Icons.person, size: 16),
                                        label: const Text('Profile'),
                                      ),
                                  ],
                                ),
                              Text(dateFmt.format(bill.createdAt), style: const TextStyle(color: Colors.grey, fontSize: 12)),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(height: 16),
                      const Text('Items', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                      const SizedBox(height: 8),
                      Card(
                        child: Column(
                          children: [
                            const Padding(
                              padding: EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                              child: Row(
                                children: [
                                  Expanded(flex: 3, child: Text('Product', style: TextStyle(color: Colors.grey, fontSize: 12))),
                                  Expanded(child: Text('Qty', style: TextStyle(color: Colors.grey, fontSize: 12), textAlign: TextAlign.center)),
                                  Expanded(child: Text('Rate', style: TextStyle(color: Colors.grey, fontSize: 12), textAlign: TextAlign.center)),
                                  Expanded(child: Text('Amount', style: TextStyle(color: Colors.grey, fontSize: 12), textAlign: TextAlign.right)),
                                ],
                              ),
                            ),
                            const Divider(height: 1),
                            ...bill.items.map((item) => Padding(
                                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                                  child: Row(
                                    children: [
                                      Expanded(flex: 3, child: Text(item.productName, overflow: TextOverflow.ellipsis)),
                                      Expanded(child: Text('${item.quantity}', textAlign: TextAlign.center)),
                                      Expanded(child: Text('₹${fmt.format(item.rate)}', textAlign: TextAlign.center)),
                                      Expanded(child: Text('₹${fmt.format(item.amount)}', textAlign: TextAlign.right, style: const TextStyle(fontWeight: FontWeight.bold))),
                                    ],
                                  ),
                                )),
                            const Divider(height: 1),
                            Padding(
                              padding: const EdgeInsets.all(16),
                              child: Row(
                                mainAxisAlignment: MainAxisAlignment.spaceBetween,
                                children: [
                                  const Text('Total', style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                                  Text('₹${fmt.format(bill.totalAmount)}',
                                      style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16, color: Color(0xFF4CAF50))),
                                ],
                              ),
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
