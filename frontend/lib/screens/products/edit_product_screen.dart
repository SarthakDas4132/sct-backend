import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/product_model.dart';
import '../../providers/product_provider.dart';

class EditProductScreen extends StatefulWidget {
  final ProductModel product;
  const EditProductScreen({super.key, required this.product});

  @override
  State<EditProductScreen> createState() => _EditProductScreenState();
}

class _EditProductScreenState extends State<EditProductScreen> {
  final _formKey = GlobalKey<FormState>();
  late final _name = TextEditingController(text: widget.product.name);
  late final _stock = TextEditingController(text: '${widget.product.currentStock}');
  late final _purchasePrice = TextEditingController(text: '${widget.product.purchasePrice}');
  late final _sellingPrice = TextEditingController(text: '${widget.product.sellingPrice}');
  late bool _isActive = widget.product.isActive;
  bool _loading = false;

  @override
  void dispose() {
    _name.dispose();
    _stock.dispose();
    _purchasePrice.dispose();
    _sellingPrice.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _loading = true);
    final success = await context.read<ProductProvider>().updateProduct(widget.product.id, {
      'name': _name.text.trim(),
      'current_stock': int.parse(_stock.text),
      'purchase_price': double.parse(_purchasePrice.text),
      'selling_price': double.parse(_sellingPrice.text),
      'is_active': _isActive,
    });
    setState(() => _loading = false);
    if (success && mounted) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Product updated!')));
      Navigator.pop(context);
    } else if (mounted) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(context.read<ProductProvider>().error ?? 'Failed')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Edit Product')),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Form(
          key: _formKey,
          child: Column(
            children: [
              TextFormField(controller: _name, decoration: const InputDecoration(labelText: 'Product Name'), validator: (v) => v!.isEmpty ? 'Required' : null),
              const SizedBox(height: 14),
              TextFormField(controller: _stock, decoration: const InputDecoration(labelText: 'Current Stock'), keyboardType: TextInputType.number, validator: (v) => v!.isEmpty ? 'Required' : null),
              const SizedBox(height: 14),
              TextFormField(controller: _purchasePrice, decoration: const InputDecoration(labelText: 'Purchase Price (₹)'), keyboardType: TextInputType.number, validator: (v) => v!.isEmpty ? 'Required' : null),
              const SizedBox(height: 14),
              TextFormField(controller: _sellingPrice, decoration: const InputDecoration(labelText: 'Selling Price (₹)'), keyboardType: TextInputType.number, validator: (v) => v!.isEmpty ? 'Required' : null),
              const SizedBox(height: 14),
              SwitchListTile(
                title: const Text('Active'),
                value: _isActive,
                activeColor: const Color(0xFF6C63FF),
                onChanged: (v) => setState(() => _isActive = v),
              ),
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: _loading ? null : _submit,
                  child: _loading
                      ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                      : const Text('Update Product'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
