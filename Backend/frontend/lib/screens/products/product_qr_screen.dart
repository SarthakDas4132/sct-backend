import 'package:flutter/material.dart';

import '../../models/product_details_model.dart';
import '../../models/product_model.dart';
import '../../models/product_qr_model.dart';
import '../../services/product_details_service.dart';
import '../billing/create_bill_screen.dart';
import 'product_qr_preview_screen.dart';

class ProductQrScreen extends StatefulWidget {
  final int productId;
  final ProductDetailsModel? initialProduct;

  const ProductQrScreen({
    super.key,
    required this.productId,
    this.initialProduct,
  });

  @override
  State<ProductQrScreen> createState() => _ProductQrScreenState();
}

class _ProductQrScreenState extends State<ProductQrScreen> {
  final ProductDetailsService _service = ProductDetailsService();
  ProductDetailsModel? _product;
  bool _loading = true;
  bool _busy = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _product = widget.initialProduct;
    Future.microtask(_load);
  }

  Future<void> _load({bool force = false}) async {
    if (_product != null && !force) {
      setState(() => _loading = false);
      return;
    }
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      _product = await _service.getProductDetails(widget.productId);
    } catch (e) {
      _error = e.toString();
    } finally {
      if (mounted) {
        setState(() => _loading = false);
      }
    }
  }

  Future<void> _generateQr() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final qr = await _service.generateProductQr(widget.productId);
      final current = _product;
      if (current != null) {
        _product = current.copyWith(qr: qr);
      } else {
        _product = await _service.getProductDetails(widget.productId);
      }
      if (mounted) setState(() {});
    } catch (e) {
      _error = e.toString();
      if (mounted) setState(() {});
    } finally {
      if (mounted) {
        setState(() => _busy = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final product = _product;
    final qr = product?.qr;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Product QR'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _busy ? null : () => _load(force: true),
          ),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : product == null
              ? Center(
                  child: Text(_error ?? 'Product not found'),
                )
              : RefreshIndicator(
                  onRefresh: () => _load(force: true),
                  child: ListView(
                    padding: const EdgeInsets.all(16),
                    children: [
                      if (_error != null)
                        Container(
                          margin: const EdgeInsets.only(bottom: 12),
                          padding: const EdgeInsets.all(12),
                          decoration: BoxDecoration(
                            color: Colors.red.withValues(alpha: 0.12),
                            borderRadius: BorderRadius.circular(12),
                            border: Border.all(color: Colors.red.withValues(alpha: 0.25)),
                          ),
                          child: Text(_error!, style: const TextStyle(color: Colors.redAccent)),
                        ),
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(product.name, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                              const SizedBox(height: 4),
                              Text(
                                product.modelNumber?.isNotEmpty == true
                                    ? product.modelNumber!
                                    : 'Permanent QR linked to this tractor product',
                                style: const TextStyle(color: Colors.grey),
                              ),
                              const SizedBox(height: 16),
                              Center(
                                child: _QrBox(
                                  qr: qr,
                                  placeholder: 'Generate QR to attach a permanent code to this product.',
                                ),
                              ),
                              const SizedBox(height: 16),
                              _InfoRow(label: 'QR Code', value: qr?.qrCode ?? 'Not generated yet'),
                              const SizedBox(height: 8),
                              _InfoRow(
                                label: 'Stock',
                                value: product.currentStock.toString(),
                              ),
                              const SizedBox(height: 8),
                              _InfoRow(
                                label: 'Price',
                                value: 'Rs ${product.sellingPrice.toStringAsFixed(0)}',
                              ),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(height: 16),
                      if (_busy) const LinearProgressIndicator(),
                      const SizedBox(height: 16),
                      Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        children: [
                          ElevatedButton.icon(
                            onPressed: _busy ? null : _generateQr,
                            icon: const Icon(Icons.qr_code_2),
                            label: Text(qr == null ? 'Generate QR' : 'Refresh QR'),
                          ),
                          OutlinedButton.icon(
                            onPressed: qr == null || _busy
                                ? null
                                : () => Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (_) => ProductQrPreviewScreen(product: product),
                                      ),
                                    ),
                            icon: const Icon(Icons.visibility),
                            label: const Text('Preview'),
                          ),
                          OutlinedButton.icon(
                            onPressed: _busy
                                ? null
                                : () => Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (_) => CreateBillScreen(
                                          initialProduct: product.toProductModel(),
                                        ),
                                      ),
                                    ),
                            icon: const Icon(Icons.point_of_sale),
                            label: const Text('Create Bill'),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
    );
  }
}

class _QrBox extends StatelessWidget {
  final ProductQrModel? qr;
  final String placeholder;

  const _QrBox({required this.qr, required this.placeholder});

  @override
  Widget build(BuildContext context) {
    final qrModel = qr;
    if (qrModel == null) {
      return Container(
        width: 260,
        height: 260,
        alignment: Alignment.center,
        padding: const EdgeInsets.all(20),
        decoration: BoxDecoration(
          color: Theme.of(context).colorScheme.surfaceContainerHighest.withValues(alpha: 0.35),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: Colors.white24),
        ),
        child: Text(
          placeholder,
          textAlign: TextAlign.center,
          style: const TextStyle(color: Colors.grey),
        ),
      );
    }

    return Container(
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(18),
        boxShadow: [
          BoxShadow(color: Colors.black.withValues(alpha: 0.18), blurRadius: 12, offset: const Offset(0, 8)),
        ],
      ),
      child: Image.memory(qrModel.bytes, width: 240, height: 240, fit: BoxFit.contain),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final String label;
  final String value;

  const _InfoRow({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Row(
      children: [
        SizedBox(
          width: 84,
          child: Text(label, style: const TextStyle(color: Colors.grey)),
        ),
        Expanded(child: Text(value, style: const TextStyle(fontWeight: FontWeight.w600))),
      ],
    );
  }
}

extension on ProductDetailsModel {
  ProductModel toProductModel() {
    return ProductModel(
      id: id,
      name: name,
      currentStock: currentStock,
      purchasePrice: purchasePrice,
      sellingPrice: sellingPrice,
      isActive: isActive,
      createdAt: createdAt,
      updatedAt: updatedAt,
    );
  }
}
