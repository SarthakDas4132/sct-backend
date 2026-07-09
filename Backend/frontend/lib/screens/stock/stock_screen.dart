import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/product_model.dart';
import '../../providers/stock_provider.dart';
import '../../providers/product_provider.dart';

class StockScreen extends StatefulWidget {
  const StockScreen({super.key});

  @override
  State<StockScreen> createState() => _StockScreenState();
}

class _StockScreenState extends State<StockScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() {
      context.read<StockProvider>().fetchLowStock();
      context.read<ProductProvider>().fetchProducts();
    });
  }

  void _showAddStockSheet(BuildContext context, ProductModel? preselected) {
    final qtyController = TextEditingController();
    // Use id-based matching to avoid object reference mismatch in dropdown
    final products = context.read<ProductProvider>().products.where((p) => p.isActive).toList();
    ProductModel? selected = preselected != null
        ? products.firstWhere((p) => p.id == preselected.id, orElse: () => products.first)
        : null;

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: const Color(0xFF1E1E2C),
      shape: const RoundedRectangleBorder(borderRadius: BorderRadius.vertical(top: Radius.circular(20))),
      builder: (ctx) => Padding(
        padding: EdgeInsets.only(left: 16, right: 16, top: 24, bottom: MediaQuery.of(ctx).viewInsets.bottom + 24),
        child: StatefulBuilder(
          builder: (ctx, setModalState) => Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Add Stock', style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
              const SizedBox(height: 16),
              DropdownButtonFormField<ProductModel>(
                value: selected,
                decoration: const InputDecoration(labelText: 'Select Product'),
                dropdownColor: const Color(0xFF2A2A3C),
                items: products.map((p) => DropdownMenuItem(
                  value: p,
                  child: Text('${p.name} (stock: ${p.currentStock})'),
                )).toList(),
                onChanged: (v) => setModalState(() => selected = v),
              ),
              const SizedBox(height: 14),
              TextField(
                controller: qtyController,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(labelText: 'Quantity to Add'),
              ),
              const SizedBox(height: 20),
              SizedBox(
                width: double.infinity,
                child: ElevatedButton(
                  onPressed: () async {
                    if (selected == null || qtyController.text.isEmpty) return;
                    final qty = int.tryParse(qtyController.text);
                    if (qty == null || qty <= 0) return;
                    Navigator.pop(ctx);
                    await context.read<StockProvider>().addStock(selected!.id, qty);
                    await context.read<StockProvider>().fetchLowStock();
                    await context.read<ProductProvider>().fetchProducts();
                  },
                  child: const Text('Add Stock'),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final stock = context.watch<StockProvider>();

    return Scaffold(
      appBar: AppBar(
        title: const Text('Stock', style: TextStyle(fontWeight: FontWeight.bold)),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<StockProvider>().fetchLowStock(),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        backgroundColor: const Color(0xFF6C63FF),
        onPressed: () => _showAddStockSheet(context, null),
        child: const Icon(Icons.add, color: Colors.white),
      ),
      body: stock.isLoading
          ? const Center(child: CircularProgressIndicator())
          : RefreshIndicator(
              onRefresh: () => context.read<StockProvider>().fetchLowStock(),
              child: stock.lowStockProducts.isEmpty
                  ? const Center(child: Text('All products have sufficient stock!'))
                  : Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Padding(
                          padding: const EdgeInsets.fromLTRB(16, 16, 16, 8),
                          child: Text(
                            '${stock.lowStockCount} low stock item(s)',
                            style: const TextStyle(color: Color(0xFFFF6B6B), fontWeight: FontWeight.bold),
                          ),
                        ),
                        Expanded(
                          child: ListView.builder(
                            padding: const EdgeInsets.symmetric(horizontal: 12),
                            itemCount: stock.lowStockProducts.length,
                            itemBuilder: (_, i) {
                              final p = stock.lowStockProducts[i];
                              return Card(
                                margin: const EdgeInsets.only(bottom: 10),
                                child: ListTile(
                                  leading: const Icon(Icons.warning_amber, color: Color(0xFFFF6B6B)),
                                  title: Text(p.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                                  subtitle: Text('Current stock: ${p.currentStock}'),
                                  trailing: ElevatedButton(
                                    style: ElevatedButton.styleFrom(padding: const EdgeInsets.symmetric(horizontal: 12)),
                                    onPressed: () => _showAddStockSheet(context, p),
                                    child: const Text('Add'),
                                  ),
                                ),
                              );
                            },
                          ),
                        ),
                      ],
                    ),
            ),
    );
  }
}
