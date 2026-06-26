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
  late final _description = TextEditingController();
  late final _category = TextEditingController();
  late final _modelNumber = TextEditingController();
  late final _horsePower = TextEditingController();
  late final _fuelType = TextEditingController();
  late final _warrantyPeriod = TextEditingController();
  late final _stock = TextEditingController(text: '${widget.product.currentStock}');
  late final _purchasePrice = TextEditingController(text: '${widget.product.purchasePrice}');
  late final _sellingPrice = TextEditingController(text: '${widget.product.sellingPrice}');
  late bool _isActive = widget.product.isActive;
  bool _loading = false;

  @override
  void dispose() {
    _name.dispose();
    _description.dispose();
    _category.dispose();
    _modelNumber.dispose();
    _horsePower.dispose();
    _fuelType.dispose();
    _warrantyPeriod.dispose();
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
      if (_description.text.trim().isNotEmpty) 'description': _description.text.trim(),
      if (_category.text.trim().isNotEmpty) 'category': _category.text.trim(),
      if (_modelNumber.text.trim().isNotEmpty) 'model_number': _modelNumber.text.trim(),
      if (_horsePower.text.trim().isNotEmpty) 'horse_power': _horsePower.text.trim(),
      if (_fuelType.text.trim().isNotEmpty) 'fuel_type': _fuelType.text.trim(),
      if (_warrantyPeriod.text.trim().isNotEmpty) 'warranty_period': _warrantyPeriod.text.trim(),
      'current_stock': int.parse(_stock.text),
      'purchase_price': double.parse(_purchasePrice.text),
      'selling_price': double.parse(_sellingPrice.text),
      'is_active': _isActive,
    });
    if (!mounted) return;
    setState(() => _loading = false);
    if (success) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Product updated!')));
      Navigator.pop(context);
    } else {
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
              _Field(controller: _name, label: 'Name', validator: _required),
              const SizedBox(height: 14),
              _Field(controller: _description, label: 'Description', maxLines: 3),
              const SizedBox(height: 14),
              _Field(controller: _category, label: 'Category'),
              const SizedBox(height: 14),
              _Field(controller: _modelNumber, label: 'Model Number'),
              const SizedBox(height: 14),
              _Field(controller: _horsePower, label: 'Horse Power'),
              const SizedBox(height: 14),
              _Field(controller: _fuelType, label: 'Fuel Type'),
              const SizedBox(height: 14),
              _Field(controller: _warrantyPeriod, label: 'Warranty Period'),
              const SizedBox(height: 14),
              _Field(
                controller: _stock,
                label: 'Current Stock',
                keyboardType: TextInputType.number,
                validator: _required,
              ),
              const SizedBox(height: 14),
              _Field(
                controller: _purchasePrice,
                label: 'Purchase Price',
                keyboardType: TextInputType.number,
                validator: _required,
              ),
              const SizedBox(height: 14),
              _Field(
                controller: _sellingPrice,
                label: 'Selling Price',
                keyboardType: TextInputType.number,
                validator: _required,
              ),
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

  String? _required(String? value) => value == null || value.trim().isEmpty ? 'Required' : null;
}

class _Field extends StatelessWidget {
  final TextEditingController controller;
  final String label;
  final TextInputType? keyboardType;
  final String? Function(String?)? validator;
  final int maxLines;

  const _Field({
    required this.controller,
    required this.label,
    this.keyboardType,
    this.validator,
    this.maxLines = 1,
  });

  @override
  Widget build(BuildContext context) {
    return TextFormField(
      controller: controller,
      keyboardType: keyboardType,
      validator: validator,
      maxLines: maxLines,
      decoration: InputDecoration(labelText: label),
    );
  }
}
