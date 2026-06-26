import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/customer_model.dart';
import '../../models/product_model.dart';
import '../../providers/bill_provider.dart';
import '../../providers/customer_provider.dart';
import '../../providers/product_provider.dart';
import '../customers/add_customer_screen.dart';
import 'bill_detail_screen.dart';

class _BillItem {
  ProductModel? product;
  int quantity;
  _BillItem({this.product, this.quantity = 1});
}

class CreateBillScreen extends StatefulWidget {
  final ProductModel? initialProduct;

  const CreateBillScreen({super.key, this.initialProduct});

  @override
  State<CreateBillScreen> createState() => _CreateBillScreenState();
}

class _CreateBillScreenState extends State<CreateBillScreen> {
  final List<_BillItem> _items = [_BillItem()];
  CustomerModel? _customer;
  bool _loading = false;

  @override
  void initState() {
    super.initState();
    Future.microtask(() {
      context.read<ProductProvider>().fetchProducts();
      context.read<CustomerProvider>().fetchCustomers();
    });
    if (widget.initialProduct != null) {
      _items[0].product = widget.initialProduct;
    }
  }

  double get _total => _items.fold(0, (sum, item) {
        if (item.product == null) return sum;
        return sum + item.product!.sellingPrice * item.quantity;
      });

  Future<void> _submit() async {
    final validItems = _items.where((i) => i.product != null && i.quantity > 0).toList();
    if (validItems.isEmpty) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Add at least one item')));
      return;
    }
    // Check stock before hitting API to avoid 409
    for (final item in validItems) {
      if (item.quantity > item.product!.currentStock) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Not enough stock for ${item.product!.name}. Available: ${item.product!.currentStock}')),
        );
        return;
      }
    }
    if (_customer == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Select a customer')));
      return;
    }
    setState(() => _loading = true);
    final bill = await context.read<BillProvider>().createBill(
      _customer!.id,
      _customer!.name,
      validItems.map((i) => {'product_id': i.product!.id, 'quantity': i.quantity}).toList(),
    );
    setState(() => _loading = false);
    if (bill != null && mounted) {
      Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => BillDetailScreen(billId: bill.id)));
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(context.read<BillProvider>().error ?? 'Failed to create bill')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final products = context.watch<ProductProvider>().products.where((p) => p.isActive).toList();
    final customers = context.watch<CustomerProvider>().customers;

    return Scaffold(
      appBar: AppBar(title: const Text('Create Bill')),
      body: Column(
        children: [
          Expanded(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: DropdownButtonFormField<CustomerModel>(
                          value: _customer,
                          decoration: const InputDecoration(labelText: 'Customer'),
                          dropdownColor: const Color(0xFF2A2A3C),
                          isExpanded: true,
                          items: customers
                              .map((c) => DropdownMenuItem(
                                    value: c,
                                    child: Text('${c.name} (${c.mobile})', overflow: TextOverflow.ellipsis),
                                  ))
                              .toList(),
                          onChanged: (v) => setState(() => _customer = v),
                        ),
                      ),
                      const SizedBox(width: 10),
                      IconButton(
                        icon: const Icon(Icons.person_add, color: Color(0xFF6C63FF)),
                        onPressed: () async {
                          final added = await Navigator.push(
                            context,
                            MaterialPageRoute(builder: (_) => const AddCustomerScreen()),
                          );
                          if (added == true && mounted) {
                            await context.read<CustomerProvider>().fetchCustomers();
                          }
                        },
                      ),
                    ],
                  ),
                  const SizedBox(height: 20),
                  const Text('Items', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 10),
                  ..._items.asMap().entries.map((entry) {
                    final i = entry.key;
                    final item = entry.value;
                    final selectedProduct = _resolveProduct(products, item.product);
                    return Card(
                      margin: const EdgeInsets.only(bottom: 10),
                      child: Padding(
                        padding: const EdgeInsets.all(12),
                        child: Row(
                          children: [
                            Expanded(
                              flex: 3,
                              child: DropdownButtonFormField<ProductModel>(
                                value: selectedProduct,
                                decoration: const InputDecoration(labelText: 'Product'),
                                dropdownColor: const Color(0xFF2A2A3C),
                                isExpanded: true,
                                items: products.map((p) => DropdownMenuItem(
                                  value: p,
                                  child: Text('${p.name} (${p.currentStock} left)', overflow: TextOverflow.ellipsis),
                                )).toList(),
                                onChanged: (v) => setState(() => _items[i].product = v),
                              ),
                            ),
                            const SizedBox(width: 10),
                            Expanded(
                              child: TextFormField(
                                initialValue: '${item.quantity}',
                                keyboardType: TextInputType.number,
                                decoration: const InputDecoration(labelText: 'Qty'),
                                onChanged: (v) => setState(() => _items[i].quantity = int.tryParse(v) ?? 1),
                              ),
                            ),
                            IconButton(
                              icon: const Icon(Icons.remove_circle, color: Color(0xFFFF6B6B)),
                              onPressed: _items.length > 1 ? () => setState(() => _items.removeAt(i)) : null,
                            ),
                          ],
                        ),
                      ),
                    );
                  }),
                  TextButton.icon(
                    onPressed: () => setState(() => _items.add(_BillItem())),
                    icon: const Icon(Icons.add),
                    label: const Text('Add Item'),
                  ),
                ],
              ),
            ),
          ),
          Container(
            padding: const EdgeInsets.all(16),
            color: const Color(0xFF1E1E2C),
            child: Row(
              children: [
                Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Text('Total', style: TextStyle(color: Colors.grey)),
                    Text('₹${_total.toStringAsFixed(2)}',
                        style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold, color: Color(0xFF4CAF50))),
                  ],
                ),
                const Spacer(),
                ElevatedButton(
                  onPressed: _loading ? null : _submit,
                  style: ElevatedButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 14)),
                  child: _loading
                      ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                      : const Text('Create Bill'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  ProductModel? _resolveProduct(List<ProductModel> products, ProductModel? selected) {
    if (selected == null) return null;
    for (final product in products) {
      if (product.id == selected.id) return product;
    }
    return null;
  }
}
