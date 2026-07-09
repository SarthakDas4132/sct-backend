import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/customer_model.dart';
import '../../models/product_model.dart';
import '../../providers/product_provider.dart';
import '../../providers/service_record_provider.dart';

class AddServiceRecordScreen extends StatefulWidget {
  final CustomerModel customer;
  const AddServiceRecordScreen({super.key, required this.customer});

  @override
  State<AddServiceRecordScreen> createState() => _AddServiceRecordScreenState();
}

class _AddServiceRecordScreenState extends State<AddServiceRecordScreen> {
  ProductModel? _product;
  DateTime _serviceDate = DateTime.now();
  final _issue = TextEditingController();
  final _remarks = TextEditingController();
  bool _saving = false;

  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<ProductProvider>().fetchProducts());
  }

  @override
  void dispose() {
    _issue.dispose();
    _remarks.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_product == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Select a product')));
      return;
    }
    setState(() => _saving = true);
    final record = await context.read<ServiceRecordProvider>().createServiceRecord({
      'customer_id': widget.customer.id,
      'product_id': _product!.id,
      'service_date': _serviceDate.toIso8601String().split('T').first,
      if (_issue.text.trim().isNotEmpty) 'issue_description': _issue.text.trim(),
      if (_remarks.text.trim().isNotEmpty) 'remarks': _remarks.text.trim(),
    });
    if (!mounted) return;
    setState(() => _saving = false);
    if (record != null) {
      Navigator.pop(context, true);
    } else {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(context.read<ServiceRecordProvider>().error ?? 'Failed to add service record')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final products = context.watch<ProductProvider>().products.where((p) => p.isActive).toList();

    return Scaffold(
      appBar: AppBar(title: const Text('Add Service Record')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: ListTile(
              leading: const Icon(Icons.person, color: Color(0xFF6C63FF)),
              title: Text(widget.customer.name, style: const TextStyle(fontWeight: FontWeight.bold)),
              subtitle: Text(widget.customer.mobile),
            ),
          ),
          const SizedBox(height: 12),
          DropdownButtonFormField<ProductModel>(
            value: _product,
            decoration: const InputDecoration(labelText: 'Product'),
            dropdownColor: const Color(0xFF2A2A3C),
            isExpanded: true,
            items: products
                .map((p) => DropdownMenuItem(value: p, child: Text(p.name, overflow: TextOverflow.ellipsis)))
                .toList(),
            onChanged: (v) => setState(() => _product = v),
          ),
          const SizedBox(height: 12),
          ListTile(
            contentPadding: EdgeInsets.zero,
            title: const Text('Service Date'),
            subtitle: Text(_serviceDate.toIso8601String().split('T').first),
            trailing: const Icon(Icons.calendar_month),
            onTap: () async {
              final picked = await showDatePicker(
                context: context,
                initialDate: _serviceDate,
                firstDate: DateTime(2020),
                lastDate: DateTime.now().add(const Duration(days: 365)),
              );
              if (picked != null) setState(() => _serviceDate = picked);
            },
          ),
          const SizedBox(height: 12),
          TextFormField(
            controller: _issue,
            decoration: const InputDecoration(labelText: 'Issue Description'),
            minLines: 2,
            maxLines: 4,
          ),
          const SizedBox(height: 12),
          TextFormField(
            controller: _remarks,
            decoration: const InputDecoration(labelText: 'Remarks'),
            minLines: 2,
            maxLines: 4,
          ),
          const SizedBox(height: 24),
          ElevatedButton(
            onPressed: _saving ? null : _submit,
            child: _saving
                ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2))
                : const Text('Save Service Record'),
          ),
        ],
      ),
    );
  }
}
