import 'package:file_picker/file_picker.dart';
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';

import '../../providers/warranty_provider.dart';

class WarrantyDetailScreen extends StatefulWidget {
  final int warrantyId;

  const WarrantyDetailScreen({super.key, required this.warrantyId});

  @override
  State<WarrantyDetailScreen> createState() => _WarrantyDetailScreenState();
}

class _WarrantyDetailScreenState extends State<WarrantyDetailScreen> {
  @override
  void initState() {
    super.initState();
    Future.microtask(() => context.read<WarrantyProvider>().fetchWarrantyDetail(widget.warrantyId));
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<WarrantyProvider>();
    final detail = provider.selectedWarranty;
    final dateFmt = DateFormat('dd MMM yyyy');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Warranty Details'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<WarrantyProvider>().fetchWarrantyDetail(widget.warrantyId),
          ),
        ],
      ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : detail == null
                  ? const Center(child: Text('Warranty not found'))
                  : RefreshIndicator(
                      onRefresh: () => context.read<WarrantyProvider>().fetchWarrantyDetail(widget.warrantyId),
                      child: ListView(
                        padding: const EdgeInsets.all(16),
                        children: [
                          Card(
                            child: Padding(
                              padding: const EdgeInsets.all(16),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  Row(
                                    children: [
                                      Icon(
                                        detail.warranty.isActive ? Icons.verified_user : Icons.error_outline,
                                        color: detail.warranty.isActive ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B),
                                      ),
                                      const SizedBox(width: 10),
                                      Expanded(
                                        child: Text(
                                          detail.warranty.warrantyNumber ?? 'Warranty #${detail.warranty.id}',
                                          style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                                        ),
                                      ),
                                    ],
                                  ),
                                  const SizedBox(height: 12),
                                  _InfoRow(label: 'Status', value: detail.warranty.status),
                                  _InfoRow(label: 'Customer', value: detail.customerName),
                                  _InfoRow(label: 'Product', value: detail.productName),
                                  _InfoRow(label: 'Purchase Date', value: dateFmt.format(detail.warranty.purchaseDate)),
                                  _InfoRow(label: 'Expiry Date', value: dateFmt.format(detail.warranty.expiryDate)),
                                  _InfoRow(label: 'Serial Number', value: detail.customerProduct?.serialNumber ?? 'Not set'),
                                  _InfoRow(label: 'Engine Number', value: detail.customerProduct?.engineNumber ?? 'Not set'),
                                  _InfoRow(label: 'Chassis Number', value: detail.customerProduct?.chassisNumber ?? 'Not set'),
                                  const SizedBox(height: 12),
                                  Wrap(
                                    spacing: 12,
                                    runSpacing: 12,
                                    children: [
                                      ElevatedButton.icon(
                                        onPressed: () => _showClaimDialog(context, detail.warranty.id),
                                        icon: const Icon(Icons.add),
                                        label: const Text('Add Claim'),
                                      ),
                                      OutlinedButton.icon(
                                        onPressed: () => _uploadDocuments(context, detail.warranty.id),
                                        icon: const Icon(Icons.upload_file),
                                        label: const Text('Upload Documents'),
                                      ),
                                      OutlinedButton.icon(
                                        onPressed: () => _editCustomerProduct(context, detail.warranty.id),
                                        icon: const Icon(Icons.qr_code_2),
                                        label: const Text('Edit Tracking'),
                                      ),
                                    ],
                                  ),
                                ],
                              ),
                            ),
                          ),
                          const SizedBox(height: 16),
                          _SectionCard(
                            title: 'Claim History',
                            child: detail.claimHistory.isEmpty
                                ? const Text('No claims yet.')
                                : Column(
                                    children: detail.claimHistory
                                        .map(
                                          (claim) => ListTile(
                                            contentPadding: EdgeInsets.zero,
                                            leading: const Icon(Icons.receipt_long),
                                            title: Text(claim.issueDescription, maxLines: 2, overflow: TextOverflow.ellipsis),
                                            subtitle: Text('${claim.status} • ${dateFmt.format(claim.claimDate)}'),
                                            trailing: PopupMenuButton<String>(
                                              onSelected: (value) => context.read<WarrantyProvider>().updateClaimStatus(
                                                    claim.id,
                                                    value,
                                                  ),
                                              itemBuilder: (_) => const [
                                                PopupMenuItem(value: 'Pending', child: Text('Mark Pending')),
                                                PopupMenuItem(value: 'Approved', child: Text('Mark Approved')),
                                                PopupMenuItem(value: 'Rejected', child: Text('Mark Rejected')),
                                              ],
                                            ),
                                          ),
                                        )
                                        .toList(),
                                  ),
                          ),
                          const SizedBox(height: 16),
                          _SectionCard(
                            title: 'Documents',
                            child: detail.documents.isEmpty
                                ? const Text('No warranty documents uploaded.')
                                : Column(
                                    children: detail.documents
                                        .map(
                                          (doc) => ListTile(
                                            contentPadding: EdgeInsets.zero,
                                            leading: const Icon(Icons.description),
                                            title: Text(doc.documentType),
                                            subtitle: Text(doc.filePath),
                                            trailing: Text(dateFmt.format(doc.uploadedAt)),
                                          ),
                                        )
                                        .toList(),
                                  ),
                          ),
                          const SizedBox(height: 16),
                          _SectionCard(
                            title: 'Service History',
                            child: detail.serviceRecords.isEmpty
                                ? const Text('No service history linked to this warranty.')
                                : Column(
                                    children: detail.serviceRecords
                                        .map(
                                          (service) => ListTile(
                                            contentPadding: EdgeInsets.zero,
                                            leading: const Icon(Icons.build),
                                            title: Text(service.issueDescription ?? 'Service Record'),
                                            subtitle: Text(dateFmt.format(service.serviceDate)),
                                          ),
                                        )
                                        .toList(),
                                  ),
                          ),
                        ],
                      ),
                    ),
    );
  }

  Future<void> _showClaimDialog(BuildContext context, int warrantyId) async {
    final issueController = TextEditingController();
    final remarksController = TextEditingController();
    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Add Warranty Claim'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            TextField(
              controller: issueController,
              decoration: const InputDecoration(labelText: 'Issue Description'),
              maxLines: 3,
            ),
            const SizedBox(height: 12),
            TextField(
              controller: remarksController,
              decoration: const InputDecoration(labelText: 'Remarks'),
              maxLines: 3,
            ),
          ],
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Cancel')),
          ElevatedButton(
            onPressed: () async {
              final ok = await context.read<WarrantyProvider>().createClaim(
                    warrantyId,
                    issueController.text.trim(),
                    remarks: remarksController.text.trim().isEmpty ? null : remarksController.text.trim(),
                  );
              if (!dialogContext.mounted) return;
              Navigator.pop(dialogContext);
              if (!context.mounted) return;
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text(ok ? 'Claim created' : context.read<WarrantyProvider>().error ?? 'Failed')),
              );
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );
  }

  Future<void> _uploadDocuments(BuildContext context, int warrantyId) async {
    final result = await FilePicker.pickFiles(
      allowMultiple: true,
      withData: true,
      type: FileType.any,
    );
    if (result == null || result.files.isEmpty) return;

    final typeController = TextEditingController(text: 'invoice');
    final ok = await showDialog<bool>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Document Type'),
        content: TextField(
          controller: typeController,
          decoration: const InputDecoration(labelText: 'Type'),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext, false), child: const Text('Cancel')),
          ElevatedButton(
            onPressed: () => Navigator.pop(dialogContext, true),
            child: const Text('Upload'),
          ),
        ],
      ),
    );
    if (ok != true) return;

    final uploaded = await context.read<WarrantyProvider>().uploadDocuments(
          warrantyId,
          result.files,
          documentType: typeController.text.trim(),
        );
    if (!context.mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text(uploaded ? 'Documents uploaded' : context.read<WarrantyProvider>().error ?? 'Failed')),
    );
  }

  Future<void> _editCustomerProduct(BuildContext context, int warrantyId) async {
    final provider = context.read<WarrantyProvider>();
    final current = provider.selectedWarranty?.customerProduct;

    final serialController = TextEditingController(text: current?.serialNumber ?? '');
    final engineController = TextEditingController(text: current?.engineNumber ?? '');
    final chassisController = TextEditingController(text: current?.chassisNumber ?? '');
    final purchaseDateController = TextEditingController(
      text: current?.purchaseDate.toIso8601String().split('T').first ?? DateTime.now().toIso8601String().split('T').first,
    );

    await showDialog<void>(
      context: context,
      builder: (dialogContext) => AlertDialog(
        title: const Text('Customer Product Tracking'),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(controller: serialController, decoration: const InputDecoration(labelText: 'Serial Number')),
              const SizedBox(height: 12),
              TextField(controller: engineController, decoration: const InputDecoration(labelText: 'Engine Number')),
              const SizedBox(height: 12),
              TextField(controller: chassisController, decoration: const InputDecoration(labelText: 'Chassis Number')),
              const SizedBox(height: 12),
              TextField(controller: purchaseDateController, decoration: const InputDecoration(labelText: 'Purchase Date (YYYY-MM-DD)')),
            ],
          ),
        ),
        actions: [
          TextButton(onPressed: () => Navigator.pop(dialogContext), child: const Text('Cancel')),
          ElevatedButton(
            onPressed: () async {
              final payload = {
                'customer_id': provider.selectedWarranty!.warranty.customerId,
                'product_id': provider.selectedWarranty!.warranty.productId,
                if (provider.selectedWarranty!.warranty.billId != null) 'bill_id': provider.selectedWarranty!.warranty.billId,
                'serial_number': serialController.text.trim().isEmpty ? null : serialController.text.trim(),
                'engine_number': engineController.text.trim().isEmpty ? null : engineController.text.trim(),
                'chassis_number': chassisController.text.trim().isEmpty ? null : chassisController.text.trim(),
                'purchase_date': purchaseDateController.text.trim(),
              };
              final ok = current == null
                  ? await provider.createCustomerProduct(payload)
                  : await provider.updateCustomerProduct(current.id, payload);
              if (!dialogContext.mounted) return;
              Navigator.pop(dialogContext);
              if (!context.mounted) return;
              ScaffoldMessenger.of(context).showSnackBar(
                SnackBar(content: Text(ok ? 'Tracking saved' : provider.error ?? 'Failed')),
              );
            },
            child: const Text('Save'),
          ),
        ],
      ),
    );
  }
}

class _SectionCard extends StatelessWidget {
  final String title;
  final Widget child;

  const _SectionCard({required this.title, required this.child});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title, style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
            const SizedBox(height: 12),
            child,
          ],
        ),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final String label;
  final String value;

  const _InfoRow({required this.label, required this.value});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(child: Text(label, style: const TextStyle(color: Colors.grey))),
          const SizedBox(width: 10),
          Expanded(child: Text(value, textAlign: TextAlign.right, style: const TextStyle(fontWeight: FontWeight.w600))),
        ],
      ),
    );
  }
}
