import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../models/product_model.dart';
import '../../providers/product_provider.dart';
import '../../services/product_details_service.dart';

class AddProductScreen extends StatefulWidget {
  const AddProductScreen({super.key});

  @override
  State<AddProductScreen> createState() => _AddProductScreenState();
}

class _AddProductScreenState extends State<AddProductScreen> {
  final _formKey = GlobalKey<FormState>();
  final _productDetailsService = ProductDetailsService();
  final _name = TextEditingController();
  final _description = TextEditingController();
  final _category = TextEditingController();
  final _modelNumber = TextEditingController();
  final _horsePower = TextEditingController();
  final _fuelType = TextEditingController();
  final _warrantyPeriod = TextEditingController();
  final _stock = TextEditingController();
  final _purchasePrice = TextEditingController();
  final _sellingPrice = TextEditingController();
  List<PlatformFile> _selectedImages = [];
  bool _isActive = true;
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

  Future<void> _pickImages() async {
    final result = await FilePicker.pickFiles(
      allowMultiple: true,
      type: FileType.image,
      withData: true,
    );
    if (result == null) return;
    setState(() => _selectedImages = result.files);
  }

  Future<void> _submit() async {
    if (!_formKey.currentState!.validate()) return;
    setState(() => _loading = true);
    final ProductModel? createdProduct = await context.read<ProductProvider>().createProduct({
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

    String message = 'Product created!';
    if (createdProduct != null && _selectedImages.isNotEmpty) {
      try {
        await _productDetailsService.uploadProductImages(createdProduct.id, _selectedImages);
        message = 'Product and images uploaded!';
      } catch (e) {
        message = 'Product created, but image upload failed: $e';
      }
    }

    setState(() => _loading = false);
    if (createdProduct != null) {
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(message)));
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
      appBar: AppBar(title: const Text('Add Product')),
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
              const SizedBox(height: 10),
              SizedBox(
                width: double.infinity,
                child: OutlinedButton.icon(
                  onPressed: _loading ? null : _pickImages,
                  icon: const Icon(Icons.photo_library_outlined),
                  label: Text(
                    _selectedImages.isEmpty
                        ? 'Select Product Images'
                        : '${_selectedImages.length} image(s) selected',
                  ),
                ),
              ),
              if (_selectedImages.isNotEmpty) ...[
                const SizedBox(height: 12),
                SizedBox(
                  height: 42,
                  child: ListView.separated(
                    scrollDirection: Axis.horizontal,
                    itemCount: _selectedImages.length,
                    separatorBuilder: (_, __) => const SizedBox(width: 8),
                    itemBuilder: (_, index) {
                      final file = _selectedImages[index];
                      return Chip(
                        label: Text(
                          file.name,
                          overflow: TextOverflow.ellipsis,
                        ),
                      );
                    },
                  ),
                ),
              ],
              const SizedBox(height: 24),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: _loading ? null : _submit,
                  child: _loading
                      ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                      : const Text('Create Product'),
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
