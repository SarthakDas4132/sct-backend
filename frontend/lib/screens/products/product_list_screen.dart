import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/product_provider.dart';
import 'add_product_screen.dart';
import 'edit_product_screen.dart';
import 'product_details_screen.dart';
import 'product_qr_screen.dart';
import 'product_qr_scanner_screen.dart';

class ProductListScreen extends StatefulWidget {
  const ProductListScreen({super.key});

  @override
  State<ProductListScreen> createState() => _ProductListScreenState();
}

class _ProductListScreenState extends State<ProductListScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<ProductProvider>().fetchProducts());
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<ProductProvider>();
    final products = provider.products;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Products', style: TextStyle(fontWeight: FontWeight.bold)),
        actions: [
          IconButton(
            icon: const Icon(Icons.qr_code_scanner),
            tooltip: 'Scan product QR',
            onPressed: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => const ProductQrScannerScreen()),
            ),
          ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<ProductProvider>().fetchProducts(),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: const Color(0xFF6C63FF),
        onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const AddProductScreen())),
        child: const Icon(Icons.add, color: Colors.white),
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : products.isEmpty
                  ? const Center(child: Text('No products found. Add one!'))
                  : RefreshIndicator(
                      onRefresh: () => context.read<ProductProvider>().fetchProducts(),
                      child: ListView.builder(
                        padding: const EdgeInsets.all(12),
                        itemCount: products.length,
                        itemBuilder: (_, i) {
                          final p = products[i];
                          return Card(
                            margin: const EdgeInsets.only(bottom: 10),
                            color: p.isActive
                                ? null
                                : Theme.of(context).colorScheme.surfaceContainerHighest.withValues(alpha: 0.35),
                            child: InkWell(
                              borderRadius: BorderRadius.circular(12),
                              onTap: () => Navigator.push(
                                context,
                                MaterialPageRoute(
                                  builder: (_) => ProductDetailsScreen(
                                    productId: p.id,
                                    fallbackProduct: p,
                                  ),
                                ),
                              ),
                              child: Padding(
                                padding: const EdgeInsets.all(14),
                                child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Row(
                                    children: [
                                      Expanded(
                                        child: Text(
                                          p.name,
                                          maxLines: 1,
                                          overflow: TextOverflow.ellipsis,
                                          style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                                        ),
                                      ),
                                      const SizedBox(width: 10),
                                      _StatusBadge(isActive: p.isActive),
                                    ],
                                  ),
                                  const SizedBox(height: 8),
                                  Text('Stock: ${p.currentStock}  |  Sell: â‚¹${p.sellingPrice}'),
                                  const SizedBox(height: 2),
                                  Text('Buy: â‚¹${p.purchasePrice}', style: const TextStyle(color: Colors.grey)),
                                  const SizedBox(height: 12),
                                  Wrap(
                                    spacing: 8,
                                    runSpacing: 8,
                                    children: [
                                      _ProductActionButton(
                                        icon: Icons.edit,
                                        label: 'Edit',
                                        color: const Color(0xFF6C63FF),
                                        onPressed: () => Navigator.push(
                                          context,
                                          MaterialPageRoute(builder: (_) => EditProductScreen(product: p)),
                                        ),
                                      ),
                                      _ProductActionButton(
                                        icon: Icons.qr_code,
                                        label: 'QR',
                                        color: const Color(0xFF03DAC6),
                                        onPressed: () => Navigator.push(
                                          context,
                                          MaterialPageRoute(
                                            builder: (_) => ProductQrScreen(
                                              productId: p.id,
                                              initialProduct: null,
                                            ),
                                          ),
                                        ),
                                      ),
                                      _ProductActionButton(
                                        icon: p.isActive ? Icons.visibility_off : Icons.visibility,
                                        label: p.isActive ? 'Deactivate' : 'Activate',
                                        color: p.isActive ? const Color(0xFFFF9800) : const Color(0xFF4CAF50),
                                        onPressed: () => _confirmToggle(context, p.id, p.name, p.isActive),
                                      ),
                                      _ProductActionButton(
                                        icon: Icons.delete,
                                        label: 'Delete',
                                        color: const Color(0xFFFF6B6B),
                                        onPressed: () => _confirmDelete(context, p.id, p.name),
                                      ),
                                    ],
                                  ),
                                ],
                                ),
                              ),
                            ),
                          );
                        },
                      ),
                    ),
    );
  }

  void _confirmDelete(BuildContext context, int id, String name) {
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: const Text('Delete Product'),
        content: Text('Delete "$name" from products list?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
          TextButton(
            onPressed: () async {
              Navigator.pop(context);
              final ok = await context.read<ProductProvider>().deleteProduct(id);
              if (!context.mounted) return;
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(
                  content: Text(
                    ok ? 'Product deleted' : context.read<ProductProvider>().error ?? 'Failed to delete product',
                  ),
                ),
              );
            },
            child: const Text('Delete', style: TextStyle(color: Color(0xFFFF6B6B))),
          ),
        ],
      ),
    );
  }

  void _confirmToggle(BuildContext context, int id, String name, bool isActive) {
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: Text(isActive ? 'Deactivate Product' : 'Activate Product'),
        content: Text(isActive ? 'Deactivate "$name"?' : 'Activate "$name"?'),
        actions: [
          TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancel')),
          TextButton(
            onPressed: () {
              Navigator.pop(context);
              context.read<ProductProvider>().toggleProductStatus(id, !isActive);
            },
            child: Text(
              isActive ? 'Deactivate' : 'Activate',
              style: TextStyle(color: isActive ? const Color(0xFFFF9800) : const Color(0xFF4CAF50)),
            ),
          ),
        ],
      ),
    );
  }
}

class _StatusBadge extends StatelessWidget {
  final bool isActive;

  const _StatusBadge({required this.isActive});

  @override
  Widget build(BuildContext context) {
    final color = isActive ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B);

    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.16),
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: color.withValues(alpha: 0.35)),
      ),
      child: Text(
        isActive ? 'Active' : 'Inactive',
        style: TextStyle(color: color, fontSize: 12, fontWeight: FontWeight.w700),
      ),
    );
  }
}

class _ProductActionButton extends StatelessWidget {
  final IconData icon;
  final String label;
  final Color color;
  final VoidCallback onPressed;

  const _ProductActionButton({
    required this.icon,
    required this.label,
    required this.color,
    required this.onPressed,
  });

  @override
  Widget build(BuildContext context) {
    return OutlinedButton.icon(
      onPressed: onPressed,
      icon: Icon(icon, size: 18),
      label: Text(label),
      style: OutlinedButton.styleFrom(
        foregroundColor: color,
        side: BorderSide(color: color.withValues(alpha: 0.45)),
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
        tapTargetSize: MaterialTapTargetSize.shrinkWrap,
      ),
    );
  }
}
