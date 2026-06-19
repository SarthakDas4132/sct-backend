import 'package:flutter/material.dart';
import 'package:mobile_scanner/mobile_scanner.dart';
import '../customers/customer_profile_screen.dart';

class QrScannerScreen extends StatefulWidget {
  const QrScannerScreen({super.key});

  @override
  State<QrScannerScreen> createState() => _QrScannerScreenState();
}

class _QrScannerScreenState extends State<QrScannerScreen> {
  final MobileScannerController _controller = MobileScannerController();
  final TextEditingController _manual = TextEditingController();
  bool _handled = false;

  @override
  void dispose() {
    _controller.dispose();
    _manual.dispose();
    super.dispose();
  }

  int? _extractCustomerId(String value) {
    final uri = Uri.tryParse(value);
    if (uri != null) {
      final fromQuery = int.tryParse(uri.queryParameters['customer_id'] ?? '');
      if (fromQuery != null) return fromQuery;
      final segments = uri.pathSegments;
      final index = segments.indexOf('customers');
      if (index != -1 && index + 1 < segments.length) {
        return int.tryParse(segments[index + 1]);
      }
    }
    final match = RegExp(r'customers/(\d+)').firstMatch(value);
    return match == null ? int.tryParse(value.trim()) : int.tryParse(match.group(1)!);
  }

  void _openProfile(String value) {
    if (_handled) return;
    final customerId = _extractCustomerId(value);
    if (customerId == null) {
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Customer details not found in QR')));
      return;
    }
    _handled = true;
    Navigator.pushReplacement(
      context,
      MaterialPageRoute(builder: (_) => CustomerProfileScreen(customerId: customerId)),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Scan Invoice QR')),
      body: Column(
        children: [
          Expanded(
            child: MobileScanner(
              controller: _controller,
              onDetect: (capture) {
                final code = capture.barcodes.firstOrNull?.rawValue;
                if (code != null) _openProfile(code);
              },
            ),
          ),
          Container(
            color: const Color(0xFF1E1E2C),
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _manual,
                    decoration: const InputDecoration(labelText: 'Invoice QR text or customer ID'),
                  ),
                ),
                const SizedBox(width: 10),
                IconButton(
                  icon: const Icon(Icons.arrow_forward, color: Color(0xFF6C63FF)),
                  onPressed: () => _openProfile(_manual.text),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
