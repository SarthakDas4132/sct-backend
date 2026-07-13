import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../../models/service_record_model.dart';

class ServiceDetailScreen extends StatelessWidget {
  final ServiceRecordModel record;
  const ServiceDetailScreen({super.key, required this.record});

  @override
  Widget build(BuildContext context) {
    final dateFmt = DateFormat('dd MMM yyyy');

    return Scaffold(
      appBar: AppBar(title: const Text('Service Details')),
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
                      const Icon(Icons.build, color: Color(0xFF03DAC6)),
                      const SizedBox(width: 10),
                      Text(record.status.toUpperCase(),
                          style: const TextStyle(color: Color(0xFF03DAC6), fontWeight: FontWeight.bold)),
                    ],
                  ),
                  const Divider(height: 24),
                  _Info(label: 'Service ID', value: '#${record.id}'),
                  _Info(label: 'Customer ID', value: '#${record.customerId}'),
                  _Info(label: 'Product ID', value: '#${record.productId}'),
                  _Info(label: 'Service Date', value: dateFmt.format(record.serviceDate)),
                  if (record.issueDescription != null) _Block(title: 'Issue', body: record.issueDescription!),
                  if (record.remarks != null) _Block(title: 'Remarks', body: record.remarks!),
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

class _Block extends StatelessWidget {
  final String title;
  final String body;
  const _Block({required this.title, required this.body});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(top: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title, style: const TextStyle(color: Colors.grey)),
          const SizedBox(height: 4),
          Text(body),
        ],
      ),
    );
  }
}
