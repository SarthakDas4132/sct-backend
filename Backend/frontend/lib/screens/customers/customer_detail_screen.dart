import 'package:flutter/material.dart';
import '../../models/customer_model.dart';
import '../services/add_service_record_screen.dart';
import '../services/service_history_screen.dart';
import '../warranty/warranty_list_screen.dart';
import 'customer_profile_screen.dart';
import 'customer_qr_screen.dart';
import 'edit_customer_screen.dart';

class CustomerDetailScreen extends StatelessWidget {
  final CustomerModel customer;
  const CustomerDetailScreen({super.key, required this.customer});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Customer Details'),
        actions: [
          IconButton(
            icon: const Icon(Icons.edit),
            onPressed: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => EditCustomerScreen(customer: customer)),
            ),
          ),
        ],
      ),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(customer.name, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 4),
                  Text(customer.customerCode, style: const TextStyle(color: Color(0xFF6C63FF))),
                  const Divider(height: 24),
                  _InfoRow(icon: Icons.phone, label: customer.mobile),
                  if (customer.email != null) _InfoRow(icon: Icons.email, label: customer.email!),
                  if (customer.address != null) _InfoRow(icon: Icons.home, label: customer.address!),
                  if (customer.location.isNotEmpty) _InfoRow(icon: Icons.location_city, label: customer.location),
                  if (customer.pincode != null) _InfoRow(icon: Icons.pin_drop, label: customer.pincode!),
                ],
              ),
            ),
          ),
          const SizedBox(height: 12),
          _ActionTile(
            icon: Icons.account_circle,
            title: 'Customer Profile',
            subtitle: 'Purchases, warranties and service records',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => CustomerProfileScreen(customerId: customer.id)),
            ),
          ),
          _ActionTile(
            icon: Icons.qr_code,
            title: 'Customer QR',
            subtitle: 'View, share and regenerate QR',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => CustomerQrScreen(customerId: customer.id)),
            ),
          ),
          _ActionTile(
            icon: Icons.verified_user,
            title: 'Warranty Records',
            subtitle: 'View warranty status',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => WarrantyListScreen(customerId: customer.id, customerName: customer.name)),
            ),
          ),
          _ActionTile(
            icon: Icons.build,
            title: 'Service History',
            subtitle: 'View service records',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => ServiceHistoryScreen(customerId: customer.id, customerName: customer.name)),
            ),
          ),
          _ActionTile(
            icon: Icons.add_task,
            title: 'Add Service Record',
            subtitle: 'Create a new service entry',
            onTap: () => Navigator.push(
              context,
              MaterialPageRoute(builder: (_) => AddServiceRecordScreen(customer: customer)),
            ),
          ),
        ],
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final IconData icon;
  final String label;
  const _InfoRow({required this.icon, required this.label});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        children: [
          Icon(icon, size: 18, color: Colors.grey),
          const SizedBox(width: 10),
          Expanded(child: Text(label)),
        ],
      ),
    );
  }
}

class _ActionTile extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;

  const _ActionTile({required this.icon, required this.title, required this.subtitle, required this.onTap});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: ListTile(
        leading: Icon(icon, color: const Color(0xFF6C63FF)),
        title: Text(title, style: const TextStyle(fontWeight: FontWeight.bold)),
        subtitle: Text(subtitle),
        trailing: const Icon(Icons.chevron_right),
        onTap: onTap,
      ),
    );
  }
}
