import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../../models/warranty_model.dart';
import '../billing/bill_detail_screen.dart';

class WarrantyDetailScreen extends StatelessWidget {
  final WarrantyModel warranty;
  const WarrantyDetailScreen({super.key, required this.warranty});

  @override
  Widget build(BuildContext context) {
    final dateFmt = DateFormat('dd MMM yyyy');
    final color = warranty.isActive ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B);

    return Scaffold(
      appBar: AppBar(title: const Text('Warranty Details')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Icon(Icons.verified_user, color: color),
                      const SizedBox(width: 10),
                      Text(warranty.status.toUpperCase(),
                          style: TextStyle(color: color, fontWeight: FontWeight.bold, fontSize: 16)),
                    ],
                  ),
                  const Divider(height: 24),
                  _Info(label: 'Warranty ID', value: '#${warranty.id}'),
                  _Info(label: 'Customer ID', value: '#${warranty.customerId}'),
                  _Info(label: 'Product ID', value: '#${warranty.productId}'),
                  _Info(label: 'Purchase Date', value: dateFmt.format(warranty.purchaseDate)),
                  _Info(label: 'Expiry Date', value: dateFmt.format(warranty.expiryDate)),
                  if (warranty.billId != null)
                    ListTile(
                      contentPadding: EdgeInsets.zero,
                      title: const Text('Invoice'),
                      subtitle: Text('Bill #${warranty.billId}'),
                      trailing: const Icon(Icons.chevron_right),
                      onTap: () => Navigator.push(
                        context,
                        MaterialPageRoute(builder: (_) => BillDetailScreen(billId: warranty.billId!)),
                      ),
                    ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _Info extends StatelessWidget {
  final String label;
  final String value;
  const _Info({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(
        children: [
          Expanded(child: Text(label, style: const TextStyle(color: Colors.grey))),
          Text(value, style: const TextStyle(fontWeight: FontWeight.bold)),
        ],
      ),
    );
  }
}
