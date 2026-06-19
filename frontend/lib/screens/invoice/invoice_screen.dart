import 'dart:io';
import 'dart:typed_data';
import 'package:flutter/material.dart';
import 'package:open_filex/open_filex.dart';
import 'package:path_provider/path_provider.dart';
import 'package:provider/provider.dart';
import 'package:share_plus/share_plus.dart';
import 'package:syncfusion_flutter_pdfviewer/pdfviewer.dart';
import '../../providers/bill_provider.dart';

class InvoiceScreen extends StatefulWidget {
  final int billId;
  final String? billNumber;

  const InvoiceScreen({super.key, required this.billId, this.billNumber});

  @override
  State<InvoiceScreen> createState() => _InvoiceScreenState();
}

class _InvoiceScreenState extends State<InvoiceScreen> {
  Uint8List? _bytes;
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadInvoice();
  }

  Future<void> _loadInvoice() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    final data = await context.read<BillProvider>().downloadInvoice(widget.billId);
    if (!mounted) return;
    setState(() {
      _bytes = data == null ? null : Uint8List.fromList(data);
      _error = data == null ? context.read<BillProvider>().error ?? 'Failed to load invoice' : null;
      _loading = false;
    });
  }

  Future<File> _writeInvoice() async {
    final bytes = _bytes;
    if (bytes == null) throw Exception('Invoice is not loaded');
    final dir = await getTemporaryDirectory();
    final name = widget.billNumber ?? 'invoice-${widget.billId}';
    final file = File('${dir.path}/$name.pdf');
    return file.writeAsBytes(bytes, flush: true);
  }

  Future<void> _download() async {
    try {
      final file = await _writeInvoice();
      await OpenFilex.open(file.path);
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  Future<void> _share() async {
    try {
      final file = await _writeInvoice();
      await Share.shareXFiles([XFile(file.path)], text: widget.billNumber ?? 'Invoice');
    } catch (e) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.toString())));
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text(widget.billNumber ?? 'Invoice'),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: _loadInvoice),
          IconButton(icon: const Icon(Icons.download), onPressed: _bytes == null ? null : _download),
          IconButton(icon: const Icon(Icons.share), onPressed: _bytes == null ? null : _share),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!, style: const TextStyle(color: Colors.red)))
              : SfPdfViewer.memory(_bytes!),
    );
  }
}
