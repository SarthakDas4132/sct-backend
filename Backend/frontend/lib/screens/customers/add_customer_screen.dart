import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../providers/customer_provider.dart';
import 'customer_form_fields.dart';

class AddCustomerScreen extends StatelessWidget {
  const AddCustomerScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Add Customer')),
      body: CustomerFormFields(
        onSubmit: (payload) async {
          final customer = await context.read<CustomerProvider>().createCustomer(payload);
          if (customer == null && context.mounted) {
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(content: Text(context.read<CustomerProvider>().error ?? 'Failed to add customer')),
            );
          }
          return customer != null;
        },
      ),
    );
  }
}
