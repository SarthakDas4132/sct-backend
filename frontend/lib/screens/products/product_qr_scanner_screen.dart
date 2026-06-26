import 'package:flutter/material.dart';
import 'package:mobile_scanner/mobile_scanner.dart';

import '../../services/product_details_service.dart';
import 'product_qr_scan_result_screen.dart';

class ProductQrScannerScreen extends StatefulWidget {
  const ProductQrScannerScreen({super.key});

  @override
  State<ProductQrScannerScreen> createState() => _ProductQrScannerScreenState();
}

class _ProductQrScannerScreenState extends State<ProductQrScannerScreen> {
  final MobileScannerController _controller = MobileScannerController();
  final TextEditingController _manualController = TextEditingController();
  final ProductDetailsService _service = ProductDetailsService();
  bool _busy = false;
  bool _handled = false;
  String? _error;

  @override
  void dispose() {
    _controller.dispose();
    _manualController.dispose();
    super.dispose();
  }

  Future<void> _scan(String value) async {
    if (_handled || value.trim().isEmpty || _busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final product = await _service.scanProductQr(value.trim());
      _handled = true;
      if (!mounted) return;
      await Navigator.pushReplacement(
        context,
        MaterialPageRoute(
          builder: (_) => ProductQrScanResultScreen(product: product),
        ),
      );
    } catch (e) {
      _error = e.toString();
      if (mounted) setState(() {});
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Product QR Scanner')),
      body: Column(
        children: [
          Expanded(
            child: Stack(
              children: [
                MobileScanner(
                  controller: _controller,
                  onDetect: (capture) {
                    final code = capture.barcodes.isNotEmpty ? capture.barcodes.first.rawValue : null;
                    if (code != null) {
                      _scan(code);
                    }
                  },
                ),
                if (_busy)
                  Container(
                    color: Colors.black.withValues(alpha: 0.4),
                    alignment: Alignment.center,
                    child: const CircularProgressIndicator(),
                  ),
              ],
            ),
          ),
          if (_error != null)
            Padding(
              padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
              child: Text(_error!, style: const TextStyle(color: Colors.redAccent)),
            ),
          Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _manualController,
                    decoration: const InputDecoration(
                      labelText: 'Paste QR value',
                      hintText: 'inventory-billing://product-scan?qr_code=...',
                    ),
                  ),
                ),
                const SizedBox(width: 12),
                ElevatedButton(
                  onPressed: _busy ? null : () => _scan(_manualController.text),
                  child: const Text('Scan'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
