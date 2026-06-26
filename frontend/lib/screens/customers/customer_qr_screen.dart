import 'package:flutter/material.dart';
import 'package:share_plus/share_plus.dart';

import '../../models/customer_model.dart';
import '../../models/customer_qr_model.dart';
import '../../services/customer_service.dart';
import 'customer_profile_screen.dart';

class CustomerQrScreen extends StatefulWidget {
  final int customerId;
  final CustomerProfileModel? initialProfile;

  const CustomerQrScreen({
    super.key,
    required this.customerId,
    this.initialProfile,
  });

  @override
  State<CustomerQrScreen> createState() => _CustomerQrScreenState();
}

class _CustomerQrScreenState extends State<CustomerQrScreen> {
  final CustomerService _service = CustomerService();
  CustomerProfileModel? _profile;
  bool _loading = true;
  bool _busy = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _profile = widget.initialProfile;
    Future.microtask(_load);
  }

  Future<void> _load({bool force = false}) async {
    if (_profile != null && !force) {
      if (mounted) setState(() => _loading = false);
      return;
    }
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      _profile = await _service.getProfile(widget.customerId);
    } catch (e) {
      _error = e.toString();
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _generateQr() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final qr = await _service.generateCustomerQr(widget.customerId);
      final current = _profile;
      if (current != null) {
        _profile = current.copyWith(qr: qr);
      } else {
        _profile = await _service.getProfile(widget.customerId);
      }
      if (mounted) setState(() {});
    } catch (e) {
      _error = e.toString();
      if (mounted) setState(() {});
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final profile = _profile;
    final customer = profile?.customer;
    final qr = profile?.qr;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Customer QR'),
        actions: [
          IconButton(
            icon: const Icon(Icons.person),
            onPressed: profile == null
                ? null
                : () => Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => CustomerProfileScreen(
                          customerId: profile.customer.id,
                          initialProfile: profile,
                        ),
                      ),
                    ),
          ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _busy ? null : () => _load(force: true),
          ),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : profile == null
              ? Center(child: Text(_error ?? 'Customer not found'))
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
                              Text(customer?.name ?? 'Customer', style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
                              const SizedBox(height: 4),
                              Text(customer?.mobile ?? '', style: const TextStyle(color: Colors.grey)),
                              const SizedBox(height: 16),
                              Center(
                                child: _QrBox(
                                  qr: qr,
                                  placeholder: 'Generate QR to attach a permanent code to this customer.',
                                ),
                              ),
                              const SizedBox(height: 16),
                              _InfoRow(label: 'QR Code', value: qr?.qrCode ?? 'Not generated yet'),
                              const SizedBox(height: 8),
                              _InfoRow(label: 'Customer Code', value: customer?.customerCode ?? ''),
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
                                : () => _shareQr(profile, qr),
                            icon: const Icon(Icons.share),
                            label: const Text('Share'),
                          ),
                          OutlinedButton.icon(
                            onPressed: _busy
                                ? null
                                : () => Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (_) => CustomerProfileScreen(
                                          customerId: profile.customer.id,
                                          initialProfile: profile,
                                        ),
                                      ),
                                    ),
                            icon: const Icon(Icons.person),
                            label: const Text('Open Profile'),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
    );
  }

  Future<void> _shareQr(CustomerProfileModel profile, CustomerQrModel qr) async {
    setState(() => _busy = true);
    try {
      await Share.shareXFiles(
        [XFile.fromData(qr.bytes, mimeType: 'image/png', name: _fileName(qr))],
        text: 'Customer QR for ${profile.customer.name}',
      );
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  String _fileName(CustomerQrModel qr) => 'customer_qr_${qr.qrCode}.png';
}

class _QrBox extends StatelessWidget {
  final CustomerQrModel? qr;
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
        child: Text(placeholder, textAlign: TextAlign.center, style: const TextStyle(color: Colors.grey)),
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
        SizedBox(width: 100, child: Text(label, style: const TextStyle(color: Colors.grey))),
        Expanded(child: Text(value, style: const TextStyle(fontWeight: FontWeight.w600))),
      ],
    );
  }
}
