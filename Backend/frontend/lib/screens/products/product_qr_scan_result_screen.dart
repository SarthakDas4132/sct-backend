import 'package:flutter/material.dart';

import '../../models/product_details_model.dart';
import 'product_details_screen.dart';

class ProductQrScanResultScreen extends StatelessWidget {
  final ProductDetailsModel product;

  const ProductQrScanResultScreen({super.key, required this.product});

  @override
  Widget build(BuildContext context) {
    return ProductDetailsScreen(
      productId: product.id,
      initialDetails: product,
    );
  }
}

