import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../../models/customer_model.dart';
import '../../providers/customer_provider.dart';
import 'customer_form_fields.dart';

class EditCustomerScreen extends StatelessWidget {
  final CustomerModel customer;
  const EditCustomerScreen({super.key, required this.customer});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Edit Customer')),
      body: CustomerFormFields(
        customer: customer,
        onSubmit: (payload) async {
          final ok = await context.read<CustomerProvider>().updateCustomer(customer.id, payload);
          if (!ok && context.mounted) {
            ScaffoldMessenger.of(context).showSnackBar(
              SnackBar(content: Text(context.read<CustomerProvider>().error ?? 'Failed to update customer')),
            );
          }
          return ok;
        },
      ),
    );
  }
}
