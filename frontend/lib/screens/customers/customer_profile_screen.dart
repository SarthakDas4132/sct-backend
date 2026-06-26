import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import 'package:provider/provider.dart';
import '../../models/customer_model.dart';
import '../../providers/customer_provider.dart';
import '../billing/bill_detail_screen.dart';
import '../services/add_service_record_screen.dart';
import '../services/service_detail_screen.dart';
import '../warranty/warranty_detail_screen.dart';
import 'customer_qr_screen.dart';

class CustomerProfileScreen extends StatefulWidget {
  final int customerId;
  final CustomerProfileModel? initialProfile;

  const CustomerProfileScreen({super.key, required this.customerId, this.initialProfile});

  @override
  State<CustomerProfileScreen> createState() => _CustomerProfileScreenState();
}

class _CustomerProfileScreenState extends State<CustomerProfileScreen> {
  @override
  void initState() {
    super.initState();
    if (widget.initialProfile != null) {
      Future.microtask(() {
        final provider = context.read<CustomerProvider>();
        provider.profile = widget.initialProfile;
        provider.selectedCustomer = widget.initialProfile!.customer;
        provider.error = null;
        provider.isLoading = false;
        provider.notifyListeners();
      });
    } else {
      Future.microtask(() => context.read<CustomerProvider>().fetchProfile(widget.customerId));
    }
  }

  @override
  Widget build(BuildContext context) {
    final provider = context.watch<CustomerProvider>();
    final profile = provider.profile ?? widget.initialProfile;
    final fmt = NumberFormat('#,##0.00');
    final dateFmt = DateFormat('dd MMM yyyy');

    return Scaffold(
      appBar: AppBar(
        title: const Text('Customer Profile'),
        actions: [
          if (profile != null)
            IconButton(
              icon: const Icon(Icons.qr_code_2),
              onPressed: () => Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => CustomerQrScreen(
                    customerId: profile.customer.id,
                    initialProfile: profile,
                  ),
                ),
              ),
            ),
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: () => context.read<CustomerProvider>().fetchProfile(widget.customerId),
          ),
        ],
      ),
      floatingActionButton: profile == null
          ? null
          : FloatingActionButton(
              backgroundColor: const Color(0xFF6C63FF),
              onPressed: () => Navigator.push(
                context,
                MaterialPageRoute(builder: (_) => AddServiceRecordScreen(customer: profile.customer)),
              ),
              child: const Icon(Icons.build, color: Colors.white),
            ),
      body: provider.isLoading
          ? const Center(child: CircularProgressIndicator())
          : provider.error != null
              ? Center(child: Text('Error: ${provider.error}', style: const TextStyle(color: Colors.red)))
              : profile == null
                  ? const Center(child: Text('Profile not found'))
                  : RefreshIndicator(
                      onRefresh: () => context.read<CustomerProvider>().fetchProfile(widget.customerId),
                      child: ListView(
                        padding: const EdgeInsets.all(16),
                        children: [
                          _CustomerHeader(customer: profile.customer),
                          const SizedBox(height: 16),
                          Card(
                            child: Padding(
                              padding: const EdgeInsets.all(16),
                              child: Column(
                                crossAxisAlignment: CrossAxisAlignment.start,
                                children: [
                                  const Text('Customer QR', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                                  const SizedBox(height: 12),
                                  if (profile.qr == null)
                                    const Text('No QR has been generated yet.')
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
                                          child: Image.memory(profile.qr!.bytes, fit: BoxFit.contain),
                                        ),
                                        const SizedBox(width: 14),
                                        Expanded(
                                          child: Column(
                                            crossAxisAlignment: CrossAxisAlignment.start,
                                            children: [
                                              Text(profile.qr!.qrCode, style: const TextStyle(fontWeight: FontWeight.w600)),
                                              const SizedBox(height: 4),
                                              Text('Permanent QR attached to this customer',
                                                  style: TextStyle(color: Colors.grey.shade400)),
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
                                          builder: (_) => CustomerQrScreen(
                                            customerId: profile.customer.id,
                                            initialProfile: profile,
                                          ),
                                        ),
                                      ),
                                      icon: const Icon(Icons.qr_code),
                                      label: Text(profile.qr == null ? 'Generate QR' : 'Open QR'),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          ),
                          const SizedBox(height: 16),
                          _SectionTitle(title: 'Purchase History', count: profile.purchasedProducts.length),
                          ...profile.purchasedProducts.map(
                            (p) => Card(
                              child: ListTile(
                                title: Text(p.productName, style: const TextStyle(fontWeight: FontWeight.bold)),
                                subtitle: Text('${p.billNumber} | Qty: ${p.quantity} | ${dateFmt.format(p.purchaseDate)}'),
                                trailing: Text('Rs ${fmt.format(p.amount)}', style: const TextStyle(color: Color(0xFF4CAF50))),
                                onTap: () => Navigator.push(
                                  context,
                                  MaterialPageRoute(builder: (_) => BillDetailScreen(billId: p.billId)),
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(height: 12),
                          _SectionTitle(title: 'Warranty Records', count: profile.warranties.length),
                          ...profile.warranties.map(
                            (w) => Card(
                              child: ListTile(
                                leading: Icon(
                                  w.isActive ? Icons.verified_user : Icons.error_outline,
                                  color: w.isActive ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B),
                                ),
                                title: Text('Product #${w.productId}', style: const TextStyle(fontWeight: FontWeight.bold)),
                                subtitle: Text('Expires ${dateFmt.format(w.expiryDate)}'),
                                trailing: _StatusPill(label: w.status, active: w.isActive),
                                onTap: () => Navigator.push(
                                  context,
                                  MaterialPageRoute(builder: (_) => WarrantyDetailScreen(warrantyId: w.id)),
                                ),
                              ),
                            ),
                          ),
                          const SizedBox(height: 12),
                          _SectionTitle(title: 'Service History', count: profile.serviceHistory.length),
                          ...profile.serviceHistory.map(
                            (s) => Card(
                              child: ListTile(
                                leading: const Icon(Icons.build, color: Color(0xFF03DAC6)),
                                title: Text(s.issueDescription ?? 'Service Record',
                                    style: const TextStyle(fontWeight: FontWeight.bold)),
                                subtitle: Text(dateFmt.format(s.serviceDate)),
                                trailing: const Icon(Icons.chevron_right),
                                onTap: () => Navigator.push(
                                  context,
                                  MaterialPageRoute(builder: (_) => ServiceDetailScreen(record: s)),
                                ),
                              ),
                            ),
                          ),
                        ],
                      ),
                    ),
    );
  }
}

class _CustomerHeader extends StatelessWidget {
  final CustomerModel customer;
  const _CustomerHeader({required this.customer});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Row(
          children: [
            CircleAvatar(
              radius: 28,
              backgroundColor: const Color(0xFF6C63FF).withOpacity(0.2),
              child: const Icon(Icons.person, color: Color(0xFF6C63FF), size: 30),
            ),
            const SizedBox(width: 14),
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(customer.name, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold)),
                  Text(customer.mobile, style: const TextStyle(color: Colors.grey)),
                  Text(customer.customerCode, style: const TextStyle(color: Color(0xFF6C63FF), fontSize: 12)),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _SectionTitle extends StatelessWidget {
  final String title;
  final int count;
  const _SectionTitle({required this.title, required this.count});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8, top: 4),
      child: Text('$title ($count)', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
    );
  }
}

class _StatusPill extends StatelessWidget {
  final String label;
  final bool active;
  const _StatusPill({required this.label, required this.active});

  @override
  Widget build(BuildContext context) {
    final color = active ? const Color(0xFF4CAF50) : const Color(0xFFFF6B6B);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(color: color.withOpacity(0.2), borderRadius: BorderRadius.circular(20)),
      child: Text(label, style: TextStyle(color: color, fontSize: 12)),
    );
  }
}
