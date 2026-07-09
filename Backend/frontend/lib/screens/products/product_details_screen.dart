import 'package:flutter/material.dart';
import 'package:file_picker/file_picker.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../models/product_details_model.dart';
import '../../models/product_model.dart';
import '../../providers/product_details_provider.dart';
import '../billing/create_bill_screen.dart';
import 'image_gallery_widget.dart';
import 'product_qr_generator_screen.dart';
import 'product_qr_screen.dart';
import 'specification_list_widget.dart';

class ProductDetailsScreen extends StatefulWidget {
  final int productId;
  final ProductModel? fallbackProduct;
  final ProductDetailsModel? initialDetails;

  const ProductDetailsScreen({
    super.key,
    required this.productId,
    this.fallbackProduct,
    this.initialDetails,
  });

  @override
  State<ProductDetailsScreen> createState() => _ProductDetailsScreenState();
}

class _ProductDetailsScreenState extends State<ProductDetailsScreen> {
  @override
  void initState() {
    super.initState();
    if (widget.initialDetails != null) {
      Future.microtask(() {
        final provider = context.read<ProductDetailsProvider>();
        provider.product = widget.initialDetails;
        provider.error = null;
        provider.isLoading = false;
        provider.notifyListeners();
      });
    } else {
      Future.microtask(
        () => context.read<ProductDetailsProvider>().fetchProductDetails(
              widget.productId,
              fallbackProduct: widget.fallbackProduct,
            ),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<ProductDetailsProvider>();
    final details = provider.product ??
        widget.initialDetails ??
        (widget.fallbackProduct != null ? ProductDetailsModel.fromProduct(widget.fallbackProduct!) : null);
    final money = NumberFormat.currency(locale: 'en_IN', symbol: '\u20B9 ', decimalDigits: 0);

    return Scaffold(
      appBar: AppBar(
        title: Text(details?.name ?? 'Product Details'),
        actions: [
          if (details != null)
            IconButton(
              icon: const Icon(Icons.qr_code_2),
              tooltip: 'Product QR',
              onPressed: () => Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => details.qr == null
                      ? ProductQrGeneratorScreen(productId: details.id)
                      : ProductQrScreen(
                          productId: details.id,
                          initialProduct: details,
                        ),
                ),
              ),
            ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<ProductDetailsProvider>().fetchProductDetails(
                  widget.productId,
                  fallbackProduct: widget.fallbackProduct,
                ),
          ),
        ],
      ),
      body: details == null
          ? Center(
              child: provider.isLoading
                  ? const CircularProgressIndicator()
                  : Text(provider.error ?? 'Product not found'),
            )
          : RefreshIndicator(
              onRefresh: () => context.read<ProductDetailsProvider>().fetchProductDetails(
                    widget.productId,
                    fallbackProduct: widget.fallbackProduct,
                  ),
              child: ListView(
                padding: const EdgeInsets.all(16),
                children: [
                  if (provider.error != null)
                    Container(
                      margin: const EdgeInsets.only(bottom: 12),
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.red.withValues(alpha: 0.12),
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(color: Colors.red.withValues(alpha: 0.25)),
                      ),
                      child: Text(provider.error!, style: const TextStyle(color: Colors.redAccent)),
                    ),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text(
                            details.name,
                            style: const TextStyle(fontSize: 24, fontWeight: FontWeight.bold),
                          ),
                          const SizedBox(height: 6),
                          Wrap(
                            spacing: 8,
                            runSpacing: 8,
                            children: [
                              _InfoChip(label: details.isActive ? 'Active' : 'Inactive'),
                              if (details.category != null && details.category!.isNotEmpty)
                                _InfoChip(label: details.category!),
                              if (details.modelNumber != null && details.modelNumber!.isNotEmpty)
                                _InfoChip(label: details.modelNumber!),
                            ],
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  ImageGalleryWidget(images: details.images, title: details.name),
                  const SizedBox(height: 16),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Text('Price: ${money.format(details.sellingPrice)}',
                              style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 10),
                          _DetailRow(label: 'Horse Power', value: details.horsePower ?? 'Not provided'),
                          _DetailRow(label: 'Fuel Type', value: details.fuelType ?? 'Not provided'),
                          _DetailRow(label: 'Stock Available', value: details.currentStock.toString()),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Description', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 10),
                          Text(
                            details.description?.trim().isNotEmpty == true
                                ? details.description!.trim()
                                : 'No description available from the API.',
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Features', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 12),
                          if (details.featureHighlights.isEmpty)
                            const Text('No feature highlights were returned by the API.')
                          else
                            ...details.featureHighlights.map(
                              (feature) => Padding(
                                padding: const EdgeInsets.only(bottom: 8),
                                child: Row(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Icon(Icons.check_circle, size: 18, color: Color(0xFF4CAF50)),
                                    const SizedBox(width: 8),
                                    Expanded(child: Text(feature)),
                                  ],
                                ),
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 16),
                  SpecificationListWidget(specifications: details.specifications),
                  const SizedBox(height: 16),
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          const Text('Product QR', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                          const SizedBox(height: 12),
                          if (details.qr == null)
                            const Text('This product does not have a QR code yet.')
                          else
                            Row(
                              children: [
                                Container(
                                  width: 88,
                                  height: 88,
                                  padding: const EdgeInsets.all(8),
                                  decoration: BoxDecoration(
                                    color: Colors.white,
                                    borderRadius: BorderRadius.circular(12),
                                  ),
                                  child: Image.memory(details.qr!.bytes, fit: BoxFit.contain),
                                ),
                                const SizedBox(width: 14),
                                Expanded(
                                  child: Column(
                                    crossAxisAlignment: CrossAxisAlignment.start,
                                    children: [
                                      Text(
                                        details.qr!.qrCode,
                                        style: const TextStyle(fontWeight: FontWeight.w600),
                                      ),
                                      const SizedBox(height: 4),
                                      Text(
                                        'Permanent QR attached to this product',
                                        style: TextStyle(color: Colors.grey.shade400),
                                      ),
                                    ],
                                  ),
                                ),
                              ],
                            ),
                          const SizedBox(height: 12),
                          Align(
                            alignment: Alignment.centerLeft,
                            child: OutlinedButton.icon(
                              onPressed: () => Navigator.push(
                                context,
                                MaterialPageRoute(
                                  builder: (_) => details.qr == null
                                      ? ProductQrGeneratorScreen(productId: details.id)
                                      : ProductQrScreen(
                                          productId: details.id,
                                          initialProduct: details,
                                        ),
                                ),
                              ),
                              icon: const Icon(Icons.qr_code),
                              label: Text(details.qr == null ? 'Generate QR' : 'Open QR'),
                            ),
                          ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),
                  LayoutBuilder(
                    builder: (context, constraints) {
                      final isWide = constraints.maxWidth >= 700;
                      final buttonWidth = isWide ? (constraints.maxWidth - 12) / 2 : constraints.maxWidth;

                      Widget actionButton({
                        required String label,
                        required IconData icon,
                        required VoidCallback onPressed,
                        bool primary = false,
                      }) {
                        final button = primary
                            ? ElevatedButton.icon(
                                onPressed: onPressed,
                                icon: Icon(icon),
                                label: Text(label),
                                style: ElevatedButton.styleFrom(
                                  minimumSize: const Size.fromHeight(54),
                                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                                ),
                              )
                            : OutlinedButton.icon(
                                onPressed: onPressed,
                                icon: Icon(icon),
                                label: Text(label),
                                style: OutlinedButton.styleFrom(
                                  minimumSize: const Size.fromHeight(54),
                                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                                ),
                              );

                        return SizedBox(width: buttonWidth, child: button);
                      }

                      final actions = <Widget>[
                        // Quotation flow is hidden until a real quotation screen/API is added.
                        // actionButton(
                        //   label: 'Generate Quotation',
                        //   icon: Icons.receipt_long,
                        //   onPressed: () {},
                        // ),
                        actionButton(
                          label: 'Create Bill',
                          icon: Icons.point_of_sale,
                          primary: true,
                          onPressed: () => Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (_) => CreateBillScreen(
                                initialProduct: ProductModel(
                                  id: details.id,
                                  name: details.name,
                                  currentStock: details.currentStock,
                                  purchasePrice: details.purchasePrice,
                                  sellingPrice: details.sellingPrice,
                                  isActive: details.isActive,
                                  createdAt: details.createdAt,
                                  updatedAt: details.updatedAt,
                                ),
                              ),
                            ),
                          ),
                        ),
                        actionButton(
                          label: 'Add Specification',
                          icon: Icons.tune,
                          onPressed: () => _addSpecificationDialog(context, details.id),
                        ),
                        actionButton(
                          label: 'Upload Images',
                          icon: Icons.upload_file,
                          onPressed: () => _uploadImages(context, details.id),
                        ),
                      ];

                      if (!isWide) {
                        return Column(
                          children: [
                            for (final action in actions) ...[
                              SizedBox(width: double.infinity, child: action),
                              const SizedBox(height: 12),
                            ],
                          ],
                        );
                      }

                      return Wrap(
                        spacing: 12,
                        runSpacing: 12,
                        children: actions,
                      );
                    },
                  ),
                ],
              ),
            ),
    );
  }

  Future<void> _addSpecificationDialog(BuildContext context, int productId) async {
    final keyController = TextEditingController();
    final valueController = TextEditingController();
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Add Specification'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: keyController,
              decoration: const InputDecoration(labelText: 'Specification Key'),
            ),
            const SizedBox(height: 12),
            TextField(
              controller: valueController,
              decoration: const InputDecoration(labelText: 'Specification Value'),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(dialogContext),
            child: const Text('Cancel'),
          ),
          ElevatedButton(
            onPressed: () async {
              final ok = await context.read<ProductDetailsProvider>().addSpecification(
                    productId,
                    keyController.text.trim(),
                    valueController.text.trim(),
                  );
              if (!dialogContext.mounted) return;
              Navigator.pop(dialogContext);
              if (!context.mounted) return;
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text(ok ? 'Specification added' : context.read<ProductDetailsProvider>().error ?? 'Failed')),
              );
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );
  }

  Future<void> _uploadImages(BuildContext context, int productId) async {
    final result = await FilePicker.pickFiles(
      allowMultiple: true,
      type: FileType.image,
      withData: true,
    );
    if (result == null || result.files.isEmpty) return;

    final ok = await context.read<ProductDetailsProvider>().uploadImages(productId, result.files);
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(ok ? 'Images uploaded' : context.read<ProductDetailsProvider>().error ?? 'Failed')),
    );
  }
}

class _DetailRow extends StatelessWidget {
  final String label;
  final String value;

  const _DetailRow({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 10),
      child: Row(
        children: [
          Expanded(
            child: Text(
              label,
              style: const TextStyle(color: Colors.grey),
            ),
          ),
          const SizedBox(width: 10),
          Text(
            value,
            style: const TextStyle(fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }
}

class _InfoChip extends StatelessWidget {
  final String label;

  const _InfoChip({required this.label});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      decoration: BoxDecoration(
        color: const Color(0xFF6C63FF).withValues(alpha: 0.14),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Text(
        label,
        style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w600),
      ),
    );
  }
}
