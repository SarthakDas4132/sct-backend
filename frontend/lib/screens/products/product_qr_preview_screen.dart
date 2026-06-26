import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:share_plus/share_plus.dart';

import '../../models/product_details_model.dart';
import '../../models/product_qr_model.dart';

class ProductQrPreviewScreen extends StatefulWidget {
  final ProductDetailsModel product;

  const ProductQrPreviewScreen({super.key, required this.product});

  @override
  State<ProductQrPreviewScreen> createState() => _ProductQrPreviewScreenState();
}

class _ProductQrPreviewScreenState extends State<ProductQrPreviewScreen> {
  bool _busy = false;

  ProductQrModel? get qr => widget.product.qr;

  @override
  Widget build(BuildContext context) {
    final qrModel = qr;
    final title = widget.product.name;

    return Scaffold(
      appBar: AppBar(
        title: const Text('QR Preview'),
      ),
      body: qrModel == null
          ? Center(
              child: Text(
                'No QR code is available for $title yet.',
                textAlign: TextAlign.center,
              ),
            )
          : ListView(
              padding: const EdgeInsets.all(16),
              children: [
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(title, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                        const SizedBox(height: 4),
                        Text(
                          widget.product.modelNumber?.isNotEmpty == true
                              ? widget.product.modelNumber!
                              : 'Permanent product QR code',
                          style: const TextStyle(color: Colors.grey),
                        ),
                        const SizedBox(height: 16),
                        Center(
                          child: Container(
                            padding: const EdgeInsets.all(14),
                            decoration: BoxDecoration(
                              color: Colors.white,
                              borderRadius: BorderRadius.circular(18),
                              boxShadow: [
                                BoxShadow(
                                  color: Colors.black.withValues(alpha: 0.22),
                                  blurRadius: 16,
                                  offset: const Offset(0, 10),
                                ),
                              ],
                            ),
                            child: Image.memory(
                              qrModel.bytes,
                              width: 260,
                              height: 260,
                              fit: BoxFit.contain,
                            ),
                          ),
                        ),
                        const SizedBox(height: 14),
                        _MetaRow(label: 'QR Code', value: qrModel.qrCode),
                        const SizedBox(height: 8),
                        _MetaRow(label: 'Generated', value: qrModel.createdAt.toLocal().toString()),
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
                    _ActionButton(
                      icon: Icons.share,
                      label: 'Share',
                      onPressed: _busy ? null : () => _shareQr(qrModel),
                    ),
                    _ActionButton(
                      icon: Icons.download,
                      label: 'Download',
                      onPressed: _busy ? null : () => _downloadQr(qrModel),
                    ),
                    _ActionButton(
                      icon: Icons.open_in_full,
                      label: 'Open Full',
                      onPressed: _busy
                          ? null
                          : () => Navigator.push(
                                context,
                                MaterialPageRoute(
                                  builder: (_) => _FullScreenQrImage(productName: title, qr: qrModel),
                                ),
                              ),
                    ),
                  ],
                ),
              ],
            ),
    );
  }

  Future<void> _shareQr(ProductQrModel qrModel) async {
    setState(() => _busy = true);
    try {
      if (kIsWeb) {
        await Share.shareXFiles(
          [XFile.fromData(qrModel.bytes, mimeType: 'image/png', name: _fileName(qrModel))],
          text: 'Product QR for ${widget.product.name}',
        );
      } else {
        await Share.shareXFiles(
          [XFile.fromData(qrModel.bytes, mimeType: 'image/png', name: _fileName(qrModel))],
          text: 'Product QR for ${widget.product.name}',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _downloadQr(ProductQrModel qrModel) async {
    setState(() => _busy = true);
    try {
      if (kIsWeb) {
        await Share.shareXFiles(
          [XFile.fromData(qrModel.bytes, mimeType: 'image/png', name: _fileName(qrModel))],
          text: 'Downloaded product QR for ${widget.product.name}',
        );
      } else {
        await Share.shareXFiles(
          [XFile.fromData(qrModel.bytes, mimeType: 'image/png', name: _fileName(qrModel))],
          text: 'Downloaded product QR for ${widget.product.name}',
        );
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  String _fileName(ProductQrModel qrModel) => 'product_qr_${qrModel.qrCode}.png';
}

class _ActionButton extends StatelessWidget {
  final IconData icon;
  final String label;
  final VoidCallback? onPressed;

  const _ActionButton({
    required this.icon,
    required this.label,
    required this.onPressed,
  });

  @override
  Widget build(BuildContext context) {
    return OutlinedButton.icon(
      onPressed: onPressed,
      icon: Icon(icon),
      label: Text(label),
      style: OutlinedButton.styleFrom(
        minimumSize: const Size(0, 52),
        padding: const EdgeInsets.symmetric(horizontal: 16),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      ),
    );
  }
}

class _MetaRow extends StatelessWidget {
  final String label;
  final String value;

  const _MetaRow({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        SizedBox(
          width: 92,
          child: Text(label, style: const TextStyle(color: Colors.grey)),
        ),
        Expanded(child: Text(value)),
      ],
    );
  }
}

class _FullScreenQrImage extends StatelessWidget {
  final String productName;
  final ProductQrModel qr;

  const _FullScreenQrImage({required this.productName, required this.qr});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(productName)),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(24),
          child: Image.memory(qr.bytes, fit: BoxFit.contain),
        ),
      ),
    );
  }
}
