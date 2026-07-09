import 'bill_model.dart';
import 'customer_qr_model.dart';
import 'service_record_model.dart';
import 'warranty_model.dart';

class CustomerModel {
  final int id;
  final String customerCode;
  final String name;
  final String mobile;
  final String? email;
  final String? address;
  final String? city;
  final String? state;
  final String? pincode;
  final DateTime createdAt;

  CustomerModel({
    required this.id,
    required this.customerCode,
    required this.name,
    required this.mobile,
    this.email,
    this.address,
    this.city,
    this.state,
    this.pincode,
    required this.createdAt,
  });

  factory CustomerModel.fromJson(Map<String, dynamic> json) => CustomerModel(
        id: json['id'],
        customerCode: json['customer_code'],
        name: json['name'],
        mobile: json['mobile'],
        email: json['email'],
        address: json['address'],
        city: json['city'],
        state: json['state'],
        pincode: json['pincode'],
        createdAt: DateTime.parse(json['created_at']),
      );

  Map<String, dynamic> toJson() => {
        'name': name,
        'mobile': mobile,
        if (email != null && email!.isNotEmpty) 'email': email,
        if (address != null && address!.isNotEmpty) 'address': address,
        if (city != null && city!.isNotEmpty) 'city': city,
        if (state != null && state!.isNotEmpty) 'state': state,
        if (pincode != null && pincode!.isNotEmpty) 'pincode': pincode,
      };

  String get location => [
        if (city != null && city!.isNotEmpty) city,
        if (state != null && state!.isNotEmpty) state,
      ].join(', ');
}

class PurchasedProductModel {
  final int billId;
  final String billNumber;
  final int productId;
  final String productName;
  final int quantity;
  final double rate;
  final double amount;
  final DateTime purchaseDate;

  PurchasedProductModel({
    required this.billId,
    required this.billNumber,
    required this.productId,
    required this.productName,
    required this.quantity,
    required this.rate,
    required this.amount,
    required this.purchaseDate,
  });

  factory PurchasedProductModel.fromJson(Map<String, dynamic> json) => PurchasedProductModel(
        billId: json['bill_id'],
        billNumber: json['bill_number'],
        productId: json['product_id'],
        productName: json['product_name'],
        quantity: json['quantity'],
        rate: double.parse(json['rate'].toString()),
        amount: double.parse(json['amount'].toString()),
        purchaseDate: DateTime.parse(json['purchase_date']),
      );
}

class CustomerProfileModel {
  final CustomerModel customer;
  final List<PurchasedProductModel> purchasedProducts;
  final List<BillModel> billHistory;
  final List<WarrantyModel> warranties;
  final List<ServiceRecordModel> serviceHistory;
  final CustomerQrModel? qr;

  CustomerProfileModel({
    required this.customer,
    required this.purchasedProducts,
    required this.billHistory,
    required this.warranties,
    required this.serviceHistory,
    required this.qr,
  });

  factory CustomerProfileModel.fromJson(Map<String, dynamic> json) => CustomerProfileModel(
        customer: CustomerModel.fromJson(json['customer']),
        purchasedProducts: (json['purchased_products'] as List? ?? [])
            .map((e) => PurchasedProductModel.fromJson(e))
            .toList(),
        billHistory: (json['bill_history'] as List? ?? []).map((e) => BillModel.fromJson(e)).toList(),
        warranties: (json['warranties'] as List? ?? []).map((e) => WarrantyModel.fromJson(e)).toList(),
        serviceHistory: (json['service_history'] as List? ?? [])
            .map((e) => ServiceRecordModel.fromJson(e))
            .toList(),
        qr: json['qr'] == null ? null : CustomerQrModel.fromJson(Map<String, dynamic>.from(json['qr'] as Map)),
      );

  CustomerProfileModel copyWith({
    CustomerQrModel? qr,
  }) {
    return CustomerProfileModel(
      customer: customer,
      purchasedProducts: purchasedProducts,
      billHistory: billHistory,
      warranties: warranties,
      serviceHistory: serviceHistory,
      qr: qr ?? this.qr,
    );
  }
}
